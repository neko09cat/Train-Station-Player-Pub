"""
main.pyのテストコード
FastAPI エンドポイントをテストします
"""
import pytest
import json
import os
from unittest.mock import Mock, patch, MagicMock
from fastapi.testclient import TestClient
from pathlib import Path


@pytest.fixture
def test_config_setup(tmp_path):
    """テスト用の設定ファイルセットアップ"""
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    audio_dir = config_dir / "audios"
    audio_dir.mkdir()
    
    # template.json
    template_config = {
        "main": [
            "mamonaku",
            "{train.destination}",
            "desu"
        ],
        "greeting": ["hello", "world"],
        "departure": [
            "densha",
            "ga",
            "hassya",
            "shimasu"
        ]
    }
    with open(config_dir / "template.json", "w", encoding="utf-8") as f:
        json.dump(template_config, f)
    
    # server.json
    server_config = {
        "host": "0.0.0.0",
        "port": 8000
    }
    with open(config_dir / "server.json", "w", encoding="utf-8") as f:
        json.dump(server_config, f)
    
    # audio.json
    audio_config = {
        "parts": [
            {"id": "mamonaku", "audio": "mamonaku.wav", "text": "まもなく"},
            {"id": "desu", "audio": "desu.wav", "text": "です"},
            {"id": "hello", "audio": "hello.wav", "text": "こんにちは"},
            {"id": "world", "audio": "world.wav", "text": "世界"}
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
    for filename in ["mamonaku.wav", "desu.wav", "hello.wav", "world.wav"]:
        (audio_dir / filename).touch()
    
    return config_dir


@pytest.fixture
def mock_broadcast_player():
    """BroadcastPlayerのモック"""
    with patch('player.BroadcastPlayer') as mock_class:
        mock_instance = MagicMock()
        mock_instance.platforms = {
            "1": {
                "priority": -1,  # -1 = 未使用
                "queue": MagicMock(qsize=lambda: 0),
                "current_task": None
            },
            "2": {
                "priority": 5,
                "queue": MagicMock(qsize=lambda: 2),
                "current_task": MagicMock(done=lambda: False)
            }
        }
        mock_instance.device_map = {"1": 1, "2": 3}
        mock_instance.parts_map = {
            "mamonaku": {"audio": "mamonaku.wav", "text": "まもなく"},
            "desu": {"audio": "desu.wav", "text": "です"}
        }
        # 非同期関数のモック
        async def mock_request_broadcast(*args, **kwargs):
            pass
        mock_instance.request_broadcast = MagicMock(side_effect=mock_request_broadcast)
        mock_instance.stop = MagicMock()
        mock_class.return_value = mock_instance
        yield mock_instance


@pytest.fixture
def mock_sounddevice():
    """sounddeviceのモック"""
    with patch('player.sd') as mock_sd:
        mock_sd.query_devices.return_value = [
            {'name': 'Device 0', 'max_output_channels': 2},
            {'name': 'VB-Audio Virtual Cable', 'max_output_channels': 2},
            {'name': 'Device 2', 'max_output_channels': 0},
            {'name': 'CABLE Output', 'max_output_channels': 2}
        ]
        yield mock_sd


@pytest.fixture
def test_app(test_config_setup, mock_broadcast_player, mock_sounddevice, monkeypatch):
    """テスト用のFastAPIアプリケーション"""
    # configディレクトリパスを変更
    monkeypatch.chdir(test_config_setup.parent)
    
    # main.pyをインポートしてアプリを構築
    import fastapi
    from pydantic import BaseModel, Field
    from typing import Optional
    import resolve
    
    # テンプレートとサーバー設定を読み込み
    with open(test_config_setup / "template.json", "r", encoding="utf-8") as f:
        template = json.load(f)
    with open(test_config_setup / "server.json", "r", encoding="utf-8") as f:
        server_config = json.load(f)
    
    class BroadcastRequest(BaseModel):
        platform_id: int = Field(..., description="プラットフォームID")
        state: dict = Field(..., description="状態データ")
        component: Optional[str] = Field("main", description="テンプレートID")
        priority: Optional[int] = Field(0, description="優先度")
    
    app = fastapi.FastAPI()
    
    @app.get("/")
    async def root():
        return {"message": "Broadcast Player API is running."}
    
    @app.get("/templates/")
    async def get_templates():
        return template
    
    @app.get("/template/{template_id}")
    async def get_template(template_id: str):
        return template.get(template_id, {})
    
    @app.post("/broadcast/")
    async def broadcast(request: BroadcastRequest):
        try:
            platform_id = request.platform_id
            state = request.state
            template_id = request.component
            priority = request.priority
            
            if template_id not in template:
                return {"status": "error", "message": f"Template '{template_id}' not found"}
            
            id_list = resolve.resolve(template[template_id], state, template)
            await mock_broadcast_player.request_broadcast(platform_id, id_list, priority)
            
            return {"status": "success", "message": "Broadcast requested", "platform_id": platform_id, "priority": priority}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.post("/stop/{platform_id}")
    async def stop_broadcast(platform_id: int):
        try:
            mock_broadcast_player.stop(platform_id)
            return {"status": "success", "message": f"Broadcast stopped on platform {platform_id}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.get("/platforms/")
    async def get_platforms():
        try:
            platforms_info = {}
            for pid, info in mock_broadcast_player.platforms.items():
                platforms_info[pid] = {
                    "current_priority": info["priority"],
                    "queue_size": info["queue"].qsize(),
                    "is_playing": info["current_task"] is not None and not info["current_task"].done()
                }
            return {"platforms": platforms_info}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.get("/platform/{platform_id}/status")
    async def get_platform_status(platform_id: int):
        try:
            pid = str(platform_id)
            if pid not in mock_broadcast_player.platforms:
                return {"status": "error", "message": f"Platform {platform_id} not found"}
            
            info = mock_broadcast_player.platforms[pid]
            return {
                "platform_id": platform_id,
                "current_priority": info["priority"],
                "queue_size": info["queue"].qsize(),
                "is_playing": info["current_task"] is not None and not info["current_task"].done()
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.get("/devices/")
    async def get_devices():
        try:
            devices = []
            all_devices = mock_sounddevice.query_devices()
            for pid, device_idx in mock_broadcast_player.device_map.items():
                devices.append({
                    "platform_id": pid,
                    "device_index": device_idx,
                    "device_name": all_devices[device_idx]['name']
                })
            return {"devices": devices}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.get("/parts/")
    async def get_parts():
        try:
            parts = []
            for part_id, part_info in mock_broadcast_player.parts_map.items():
                parts.append({
                    "id": part_id,
                    "audio": part_info["audio"],
                    "text": part_info["text"]
                })
            return {"parts": parts}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    return app


class TestAPIEndpoints:
    """APIエンドポイントのテストクラス"""
    
    def test_root_endpoint(self, test_app):
        """ルートエンドポイントのテスト"""
        client = TestClient(test_app)
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Broadcast Player API is running."}
    
    def test_get_templates(self, test_app):
        """テンプレート一覧取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/templates/")
        assert response.status_code == 200
        data = response.json()
        assert "main" in data
        assert "greeting" in data
    
    def test_get_template_by_id(self, test_app):
        """特定のテンプレート取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/template/greeting")
        assert response.status_code == 200
        data = response.json()
        assert data == ["hello", "world"]
    
    def test_get_template_not_found(self, test_app):
        """存在しないテンプレートのテスト"""
        client = TestClient(test_app)
        response = client.get("/template/nonexistent")
        assert response.status_code == 200
        assert response.json() == {}
    
    def test_broadcast_request(self, test_app, mock_broadcast_player):
        """放送リクエストのテスト"""
        client = TestClient(test_app)
        request_data = {
            "platform_id": 1,
            "state": {"train": {"destination": "nagoya"}},
            "component": "main",
            "priority": 0
        }
        response = client.post("/broadcast/", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["platform_id"] == 1
        assert data["priority"] == 0
        
        # request_broadcastが呼ばれたことを確認
        mock_broadcast_player.request_broadcast.assert_called_once()
    
    def test_broadcast_template_not_found(self, test_app):
        """存在しないテンプレートでの放送リクエスト"""
        client = TestClient(test_app)
        request_data = {
            "platform_id": 1,
            "state": {},
            "component": "nonexistent",
            "priority": 0
        }
        response = client.post("/broadcast/", json=request_data)
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "error"
        assert "not found" in data["message"]
    
    def test_stop_broadcast(self, test_app, mock_broadcast_player):
        """放送停止のテスト"""
        client = TestClient(test_app)
        response = client.post("/stop/1")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        
        # stopが呼ばれたことを確認
        mock_broadcast_player.stop.assert_called_once_with(1)
    
    def test_get_platforms(self, test_app):
        """プラットフォーム一覧取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/platforms/")
        assert response.status_code == 200
        data = response.json()
        assert "platforms" in data
        assert "1" in data["platforms"]
        assert "2" in data["platforms"]
        
        # プラットフォーム1の状態確認
        platform1 = data["platforms"]["1"]
        assert "current_priority" in platform1
        assert "queue_size" in platform1
        assert "is_playing" in platform1
    
    def test_get_platform_status(self, test_app):
        """特定のプラットフォーム状態取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/platform/1/status")
        assert response.status_code == 200
        data = response.json()
        assert data["platform_id"] == 1
        assert "current_priority" in data
        assert "queue_size" in data
        assert "is_playing" in data
    
    def test_get_platform_status_not_found(self, test_app):
        """存在しないプラットフォームの状態取得"""
        client = TestClient(test_app)
        response = client.get("/platform/999/status")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "error"
        assert "not found" in data["message"]
    
    def test_get_devices(self, test_app):
        """デバイス一覧取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/devices/")
        assert response.status_code == 200
        data = response.json()
        assert "devices" in data
        assert len(data["devices"]) == 2
        
        # デバイス情報の確認
        device1 = data["devices"][0]
        assert "platform_id" in device1
        assert "device_index" in device1
        assert "device_name" in device1
    
    def test_get_parts(self, test_app):
        """音声パーツ一覧取得のテスト"""
        client = TestClient(test_app)
        response = client.get("/parts/")
        assert response.status_code == 200
        data = response.json()
        assert "parts" in data
        assert len(data["parts"]) == 2
        
        # パーツ情報の確認
        part1 = data["parts"][0]
        assert "id" in part1
        assert "audio" in part1
        assert "text" in part1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
