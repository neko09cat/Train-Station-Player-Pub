import numpy as np
import sounddevice as sd
from pydub import AudioSegment
import os
import json
import asyncio
import time

class BroadcastPlayer:
    def __init__(self, config_dir='config'):
        base_path = os.path.dirname(os.path.abspath(__file__))
        self.config_path = os.path.join(base_path, config_dir, 'audio.json')
        self.device_json_path = os.path.join(base_path, config_dir, 'device.json')
        self.audio_dir = os.path.join(base_path, config_dir, 'audios')
        
        self.device_map = {}
        # ホームごとの状態管理
        # priority: 現在流れている(または待機中の最高)優先度
        # queue: 放送待ちのリスト
        # current_task: 現在再生中のasyncioタスク
        self.platforms = {} 
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        except Exception as e:
            print(f"⚠️ audio.jsonの読み込みに失敗: {e}")
            self.config = {"parts": []}
        try:
            with open(self.device_json_path, 'r', encoding='utf-8') as f:
                self.devices_config = json.load(f)
        except Exception as e:
            print(f"⚠️ device.jsonの読み込みに失敗: {e}")
            self.devices_config = {"platforms": {}}
        
        self.parts_map = {p["id"]: {"audio": p["audio"], "text": p.get("text", p["id"])} 
                          for p in self.config.get("parts", [])}
        
        self._setup_devices(self.devices_config.get("platforms", {}))

    def _setup_devices(self, platforms_config):
        """キーワードでデバイスIDを特定する"""
        all_devices = sd.query_devices()
        
        for p_id, info in platforms_config.items():
            pid_str = str(p_id)
            keyword = info.get('keyword', '')
            found_id = next((i for i, d in enumerate(all_devices) 
                             if keyword.lower() in d['name'].lower() and d['max_output_channels'] > 0), None)
            
            if found_id is not None:
                self.device_map[pid_str] = found_id
                # ホームごとのキューと状態を初期化
                self.platforms[pid_str] = {
                    "priority": -1,  # -1 = 未使用（優先度なし）
                    "queue": asyncio.PriorityQueue(),
                    "current_task": None
                }
                print(f"✅ Platform {p_id} ({info.get('note', '')}) -> Device {found_id} ({all_devices[found_id]['name']})")
            else:
                print(f"⚠️ Platform {p_id} のデバイスが見つかりません: {keyword}")

    def _build_audio(self, id_list):
        """指定されたディレクトリから音声を読み込んで結合"""
        combined = AudioSegment.empty()
        text_parts = []
        for pid in id_list:
            part_info = self.parts_map.get(pid)
            if part_info:
                text_parts.append(part_info["text"])
                filename = part_info["audio"]
                path = os.path.join(self.audio_dir, filename)
                if os.path.exists(path):
                    combined += AudioSegment.from_wav(path)
                else:
                    print(f"⚠️ 音声ファイルが足りないよ: {path}")
        
        if len(combined) == 0: return None, None, ""

        samples = np.array(combined.get_array_of_samples()).astype(np.float32)
        samples /= (2**15)
        if combined.channels == 2:
            samples = samples.reshape((-1, 2))
        return samples, combined.frame_rate, "".join(text_parts)

    async def request_broadcast(self, platform_id, id_list, priority):
        """放送リクエストを受け取り、キューに追加または割り込みを行う"""
        pid = str(platform_id)
        if pid not in self.platforms:
            print(f"❌ 未登録のホーム: {pid}")
            return

        expire_at = time.time() + 120
        timestamp = time.time()

        await self.platforms[pid]["queue"].put((priority, timestamp, expire_at, id_list))
        current_pri = self.platforms[pid]["priority"]
        if current_pri == -1 or priority < current_pri:
            if current_pri != -1:
                print(f"⚡ [P{pid}] 優先度 {priority} の放送が {current_pri} を割り込みました")
            if self.platforms[pid]["current_task"] and not self.platforms[pid]["current_task"].done():
                self.platforms[pid]["current_task"].cancel()
                sd.stop(self.device_map[pid])

    async def _worker(self, pid):
        """キューの中身を順番に再生する常駐ループ"""
        p_info = self.platforms[pid]
        while True:
            pri, ts, expire, id_list = await p_info["queue"].get()
            if time.time() > expire:
                print(f"⏰ [P{pid}] 放送リクエストの有効期限切れ: {id_list}")
                p_info["queue"].task_done()
                continue
            p_info["current_task"] = asyncio.create_task(self._play_audio_task(pid,pri, id_list))
            try:
                await p_info["current_task"]
                p_info["queue"].task_done()
            except asyncio.CancelledError:
                print(f"⛔ [P{pid}] 放送がキャンセルされました: {id_list}")
                await p_info["queue"].put((pri,ts,expire,id_list))
                p_info["queue"].task_done()
    
    async def _play_audio_task(self, pid, priority, id_list):
        try:
            self.platforms[pid]["priority"] = priority
            samples,fs,text = self._build_audio(id_list)
            if samples is not None and fs is not None:
                print(f"▶️ [P{pid}] 放送開始: {text} (優先度 {priority})")
                sd.play(samples, fs, device=self.device_map[pid])
                duration = len(samples) / fs
                await asyncio.sleep(duration)
                sd.wait()
                print(f"⏹️ [P{pid}] 放送終了: {text}")

        finally:
            self.platforms[pid]["priority"] = -1


    def stop(self, platform_id):
        """指定したホームの音を止める"""
        pid = str(platform_id)
        if pid in self.platforms and self.platforms[pid]["current_task"]:
            self.platforms[pid]["current_task"].cancel()
            sd.stop(self.device_map[pid])