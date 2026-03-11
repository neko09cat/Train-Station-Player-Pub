import resolve
import player
import json
import fastapi
from pydantic import BaseModel, Field
from typing import Optional, Any
import asyncio

class BroadcastRequest(BaseModel):
    platform_id: int = Field(..., description="プラットフォームID（1番ホーム、2番ホームなど）")
    state: dict = Field(..., description="放送内容を生成するための状態データ")
    component: Optional[str] = Field("main", description="使用するテンプレートID")
    priority: Optional[int] = Field(0, description="優先度（数値が小さいほど高優先度）")

def main():
    try:
        with open("config/template.json", "r", encoding="utf-8") as f:
            template = json.load(f)
    except FileNotFoundError:
        print("Error: 'config/template.json' が見つかりません。テンプレートファイルを配置してください。")
        return
    except json.JSONDecodeError as e:
        print(f"Error: 'config/template.json' のJSON形式が不正です。詳細: {str(e)}")
        return
    try:
        with open("config/server.json", "r", encoding="utf-8") as f:
            server_config = json.load(f)
    except FileNotFoundError:
        print("Error: 'config/server.json' が見つかりません。サーバー設定ファイルを配置してください。")
        return
    except json.JSONDecodeError as e:
        print(f"Error: 'config/server.json' のJSON形式が不正です。詳細: {str(e)}")
        return

    # BroadcastPlayerを一度だけ初期化
    broadcast_player = player.BroadcastPlayer()

    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def lifespan(app: fastapi.FastAPI):
        for pid in broadcast_player.platforms.keys():
            asyncio.create_task(broadcast_player._worker(pid))
        print("✅ BroadcastPlayer workers started")
        yield

    
    app = fastapi.FastAPI(lifespan=lifespan)

    @app.get("/")
    async def root():
        """APIのルートエンドポイント - 動作確認用"""
        return {"message": "Broadcast Player API is running."}
    
    @app.get("/templates/")
    async def get_templates():
        """利用可能なすべてのテンプレートを取得します"""
        return template
    
    @app.get("/template/{template_id}")
    async def get_template(template_id: str):
        """指定されたIDのテンプレート詳細を取得します"""
        return template.get(template_id, {})
    
    @app.post("/broadcast/")
    async def broadcast(request: BroadcastRequest):
        """
        放送リクエストを受け付けて指定されたプラットフォームで音声を再生します。
        
        - **platform_id**: 1番ホーム、2番ホームなどのプラットフォーム番号
        - **state**: テンプレート展開に使用する状態データ（列車情報など）
        - **component**: 使用するテンプレートID（デフォルト: "main"）
        - **priority**: 優先度（0が最高優先度、デフォルト: 0）
        """
        try:
            platform_id = request.platform_id
            state = request.state
            template_id = request.component
            priority = request.priority
            
            # テンプレートの存在確認
            if template_id not in template:
                return {"status": "error", "message": f"Template '{template_id}' not found"}
            
            # 音声IDリストを解決
            id_list = resolve.resolve(template[template_id], state, template)
            
            # 放送リクエスト
            await broadcast_player.request_broadcast(platform_id, id_list, priority)
            
            return {"status": "success", "message": "Broadcast requested", "platform_id": platform_id, "priority": priority}
        
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.post("/stop/{platform_id}")
    async def stop_broadcast(platform_id: int):
        """
        指定されたプラットフォームの放送を停止します。
        
        - **platform_id**: 停止するプラットフォーム番号
        """
        try:
            broadcast_player.stop(platform_id)
            return {"status": "success", "message": f"Broadcast stopped on platform {platform_id}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    @app.get("/platforms/")
    async def get_platforms():
        """
        登録されているすべてのプラットフォーム情報を取得します。
        """
        try:
            platforms_info = {}
            for pid, info in broadcast_player.platforms.items():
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
        """
        指定されたプラットフォームの現在の状態を取得します。
        
        - **platform_id**: 状態を取得するプラットフォーム番号
        """
        try:
            pid = str(platform_id)
            if pid not in broadcast_player.platforms:
                return {"status": "error", "message": f"Platform {platform_id} not found"}
            
            info = broadcast_player.platforms[pid]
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
        """
        登録されているすべての音声デバイス情報を取得します。
        """
        import sounddevice as sd
        try:
            devices = []
            all_devices = sd.query_devices()
            for pid, device_idx in broadcast_player.device_map.items():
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
        """
        利用可能なすべての音声パーツ情報を取得します。
        """
        try:
            parts = []
            for part_id, part_info in broadcast_player.parts_map.items():
                parts.append({
                    "id": part_id,
                    "audio": part_info["audio"],
                    "text": part_info["text"]
                })
            return {"parts": parts}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    import uvicorn
    uvicorn.run(app, host=server_config.get("host", "localhost"), port=server_config.get("port", 8000))


if __name__ == "__main__":
    main()
