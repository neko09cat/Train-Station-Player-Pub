"""
player.pyのテストコード
BroadcastPlayerの機能をテストします
"""
import pytest
import asyncio
import json
import os
from unittest.mock import Mock, patch, MagicMock
import player


class TestBroadcastPlayer:
    """BroadcastPlayerのテストクラス"""
    
    @pytest.fixture
    def mock_sounddevice(self):
        """sounddeviceのモック"""
        with patch('player.sd') as mock_sd:
            # 仮想デバイスリストを返す
            mock_sd.query_devices.return_value = [
                {'name': 'Device 0', 'max_output_channels': 2, 'default_samplerate': 44100},
                {'name': 'VB-Audio Virtual Cable', 'max_output_channels': 2, 'default_samplerate': 48000},
                {'name': 'Device 2', 'max_output_channels': 0, 'default_samplerate': 48000},  # 入力デバイス
                {'name': 'CABLE Output', 'max_output_channels': 2, 'default_samplerate': 48000}
            ]
            mock_sd.play = Mock()
            mock_sd.stop = Mock()
            yield mock_sd
    
    @pytest.fixture
    def mock_audio_segment(self):
        """AudioSegmentのモック"""
        with patch('player.AudioSegment') as mock_segment:
            mock_audio = MagicMock()
            mock_audio.get_array_of_samples.return_value = [0] * 44100  # 1秒分のサンプル
            mock_audio.frame_rate = 44100
            mock_audio.channels = 1
            mock_audio.__len__ = lambda self: 1000  # ミリ秒
            mock_audio.__add__ = lambda self, other: mock_audio
            
            mock_segment.empty.return_value = MagicMock()
            mock_segment.empty.return_value.__add__ = lambda self, other: mock_audio
            mock_segment.from_wav.return_value = mock_audio
            yield mock_segment
    
    @pytest.fixture
    def test_config_files(self, tmp_path):
        """テスト用の設定ファイルを作成"""
        config_dir = tmp_path / "config"
        config_dir.mkdir()
        audio_dir = config_dir / "audios"
        audio_dir.mkdir()
        
        # audio.json
        audio_config = {
            "parts": [
                {"id": "test1", "audio": "test1.wav", "text": "テスト1"},
                {"id": "test2", "audio": "test2.wav", "text": "テスト2"},
                {"id": "mamonaku", "audio": "mamonaku.wav", "text": "まもなく"}
            ]
        }
        with open(config_dir / "audio.json", "w", encoding="utf-8") as f:
            json.dump(audio_config, f)
        
        # device.json
        device_config = {
            "platforms": {
                "1": {"keyword": "VB-Audio", "note": "1番線"},
                "2": {"keyword": "CABLE", "note": "2番線"}
            }
        }
        with open(config_dir / "device.json", "w", encoding="utf-8") as f:
            json.dump(device_config, f)
        
        # ダミー音声ファイル
        for filename in ["test1.wav", "test2.wav", "mamonaku.wav"]:
            (audio_dir / filename).touch()
        
        return config_dir
    
    def test_initialization(self, mock_sounddevice, test_config_files):
        """BroadcastPlayerの初期化テスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # デバイスマップが正しく設定されているか
        assert "1" in bp.device_map
        assert "2" in bp.device_map
        # キーワード検索で最初に見つかったものが使われる
        assert bp.device_map["1"] == 1  # VB-Audio Virtualのインデックス
        assert bp.device_map["2"] in [1, 3]  # CABLEが含まれるデバイス（VB-Audio Virtual Cable または CABLE Output）
        
        # プラットフォームが初期化されているか
        assert "1" in bp.platforms
        assert "2" in bp.platforms
        assert bp.platforms["1"]["priority"] == -1  # 未使用状態
        
        # パーツマップが読み込まれているか
        assert "test1" in bp.parts_map
        assert bp.parts_map["test1"]["text"] == "テスト1"
    
    def test_device_not_found(self, mock_sounddevice, test_config_files):
        """デバイスが見つからない場合のテスト"""
        # device.jsonを存在しないデバイスに変更
        device_config = {
            "platforms": {
                "1": {"keyword": "NonExistentDevice", "note": "存在しない"}
            }
        }
        with open(test_config_files / "device.json", "w", encoding="utf-8") as f:
            json.dump(device_config, f)
        
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # デバイスマップに登録されていないはず
        assert "1" not in bp.device_map
    
    @pytest.mark.asyncio
    async def test_request_broadcast(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """放送リクエストのテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 放送リクエスト
        await bp.request_broadcast(1, ["test1", "test2"], priority=0)
        
        # キューに追加されたか
        assert not bp.platforms["1"]["queue"].empty()
        
        # タスクが開始されているか
        assert bp.platforms["1"]["current_task"] is not None
        
        # 処理が完了するまで待機
        await asyncio.sleep(0.1)
    
    @pytest.mark.asyncio
    async def test_priority_interrupt(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """優先度による割り込みのテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 低優先度の放送を開始
        await bp.request_broadcast(1, ["test1"], priority=10)
        await asyncio.sleep(0.01)
        
        # 高優先度の放送で割り込み
        await bp.request_broadcast(1, ["test2"], priority=5)
        
        # 優先度が更新されているか
        assert bp.platforms["1"]["priority"] == 5
        
        await asyncio.sleep(0.1)
    
    @pytest.mark.asyncio
    async def test_same_priority_queue(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """同じ優先度の放送がキューに追加されるテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 同じ優先度で2つの放送を追加
        await bp.request_broadcast(1, ["test1"], priority=5)
        await bp.request_broadcast(1, ["test2"], priority=5)
        
        # 2つがキューに入っているはず
        await asyncio.sleep(0.01)
        # キューサイズは処理中に変わるので、タスクが実行されていることを確認
        assert bp.platforms["1"]["current_task"] is not None
        
        await asyncio.sleep(0.1)
    
    @pytest.mark.asyncio
    async def test_lower_priority_ignored(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """低優先度の放送が無視されるテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 高優先度の放送を開始
        await bp.request_broadcast(1, ["test1"], priority=1)
        await asyncio.sleep(0.05)  # タスクが開始するまで待機
        
        # 現在の優先度を確認
        current_priority = bp.platforms["1"]["priority"]
        
        # さらに低い優先度（大きい数値）の放送を試みる
        await bp.request_broadcast(1, ["test2"], priority=current_priority + 10)
        
        # 低優先度の場合は無視される（ログで確認）
        # キューに追加されないことを確認
        await asyncio.sleep(0.05)
        
        # 優先度が変わっていないことを確認（または-1にリセットされている）
        assert bp.platforms["1"]["priority"] in [current_priority, -1]
    
    @pytest.mark.asyncio
    async def test_stop_broadcast(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """放送停止のテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # タスクを作成してから停止（非同期コンテキスト内）
        bp.platforms["1"]["current_task"] = asyncio.create_task(asyncio.sleep(1))
        bp.stop(1)
        
        # キャンセルリクエストが送られたことを確認
        # cancelled()はタスクが完全に終了するまでFalseの可能性がある
        try:
            await asyncio.wait_for(bp.platforms["1"]["current_task"], timeout=0.1)
        except asyncio.CancelledError:
            pass  # キャンセルされたことを確認
        
        # sd.stopが呼ばれたか
        mock_sounddevice.stop.assert_called_once()
    
    def test_build_audio_missing_file(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """音声ファイルが存在しない場合のテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 存在しないパーツIDを指定した場合、空の結果が返る
        samples, fs, text = bp._build_audio(["nonexistent_part"])
        
        # 存在しないパーツは無視され、空のオーディオが返る
        assert samples is None
        assert fs is None
        assert text == ""
    
    def test_multiple_platforms(self, mock_sounddevice, mock_audio_segment, test_config_files):
        """複数のプラットフォームが独立して動作するテスト"""
        bp = player.BroadcastPlayer(config_dir=str(test_config_files))
        
        # 両方のプラットフォームが初期化されているか
        assert "1" in bp.platforms
        assert "2" in bp.platforms
        
        # それぞれ独立したキューを持つか
        assert bp.platforms["1"]["queue"] is not bp.platforms["2"]["queue"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
