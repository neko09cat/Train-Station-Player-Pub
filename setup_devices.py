"""
音声デバイス設定アシスタント
このPCで利用可能な音声デバイスを検出し、device.jsonを生成します。
"""

import json
import platform

def list_audio_devices():
    """利用可能な音声デバイスを列挙"""
    devices = []
    
    try:
        import sounddevice as sd
        device_list = sd.query_devices()
        
        for idx, device in enumerate(device_list):
            if device['max_output_channels'] > 0:  # 出力デバイスのみ
                devices.append({
                    'index': idx,
                    'name': device['name'],
                    'channels': device['max_output_channels'],
                    'sample_rate': device['default_samplerate']
                })
    except ImportError:
        print("sounddeviceがインストールされていません。インストール中...")
        import subprocess
        subprocess.run(["pip", "install", "sounddevice"], check=True)
        import sounddevice as sd
        return list_audio_devices()
    except Exception as e:
        print(f"エラー: {e}")
        if platform.system() == "Windows":
            print("\nPowerShellで手動確認する場合:")
            print("Get-AudioDevice -List")
        else:
            print(f"\n{platform.system()}で音声デバイスを確認する場合:")
            if platform.system() == "Linux":
                print("aplay -l  # ALSAデバイス")
                print("pactl list sinks  # PulseAudioデバイス")
            elif platform.system() == "Darwin":
                print("system_profiler SPAudioDataType")
        return []
    
    return devices

def create_device_config():
    """device.jsonを作成"""
    print("=" * 60)
    print("音声デバイス設定アシスタント")
    print("=" * 60)
    print()
    
    devices = list_audio_devices()
    
    if not devices:
        print("音声デバイスが検出できませんでした。")
        return
    
    print("検出された音声出力デバイス:")
    print()
    for device in devices:
        print(f"[{device['index']}] {device['name']}")
        print(f"    チャンネル数: {device['channels']}, サンプルレート: {device['sample_rate']} Hz")
        print()
    
    # プラットフォーム設定
    config = {
        "platforms": {}
    }
    
    # 1番線の設定（必須）
    print("-" * 60)
    print("1番線（ホーム）の設定【必須】")
    while True:
        platform1_idx = input("デバイス番号を入力してください: ").strip()
        
        if platform1_idx.isdigit():
            platform1_idx = int(platform1_idx)
            # sounddeviceのインデックスで検索
            selected_device = next((d for d in devices if d['index'] == platform1_idx), None)
            if selected_device:
                note = input("メモ（例: 1番線：上りホーム）[Enter: 1番線：ホーム]: ").strip()
                keyword = input(f"デバイス識別キーワード [Enter: {selected_device['name']}]: ").strip()
                config["platforms"]["1"] = {
                    "keyword": keyword or selected_device['name'],
                    "note": note or "1番線：ホーム"
                }
                break
            else:
                valid_indices = [d['index'] for d in devices]
                print(f"エラー: 有効なデバイス番号は {valid_indices} です。")
        else:
            print("エラー: 数字を入力してください。")
    
    # 追加のプラットフォーム（任意）
    print()
    print("=" * 60)
    print("追加のプラットフォーム設定（任意）")
    print("=" * 60)
    
    while True:
        print("-" * 60)
        add_more = input("プラットフォームを追加しますか？ (y/n): ").strip().lower()
        if add_more != 'y':
            break
        
        platform_num = input("プラットフォーム番号を入力してください（例: 2, 3, 4...）: ").strip()
        device_idx = input("デバイス番号を入力してください: ").strip()
        note = input("メモ（例: 2番線：下りホーム）: ").strip()
        
        if device_idx.isdigit():
            device_idx = int(device_idx)
            # sounddeviceのインデックスで検索
            selected_device = next((d for d in devices if d['index'] == device_idx), None)
            if selected_device:
                keyword = input(f"デバイス識別キーワード [Enter: {selected_device['name']}]: ").strip()
                config["platforms"][platform_num] = {
                    "keyword": keyword or selected_device['name'],
                    "note": note or f"{platform_num}番線"
                }
                print(f"✓ {platform_num}番線を追加しました。")
            else:
                valid_indices = [d['index'] for d in devices]
                print(f"エラー: 有効なデバイス番号は {valid_indices} です。")
        else:
            print("エラー: 数字を入力してください。")
    
    # 保存
    output_path = "config/device.json"
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=4)
    
    print()
    print("=" * 60)
    print(f"設定を {output_path} に保存しました。")
    print("=" * 60)
    print()
    print("設定内容:")
    print(json.dumps(config, ensure_ascii=False, indent=4))

if __name__ == "__main__":
    create_device_config()
