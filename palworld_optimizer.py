import os
import shutil
import time

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def get_engine_ini_path():
    appdata = os.environ.get('LOCALAPPDATA', '')
    if not appdata:
        return None
    
    path = os.path.join(appdata, 'Pal', 'Saved', 'Config', 'Windows')
    if not os.path.exists(path):
        return None
        
    return os.path.join(path, 'Engine.ini')

def build_ue5_settings(vram_gb):
    # Calculate 75% of total VRAM for the streaming pool
    pool_size = max(2048, int((vram_gb * 1024) * 0.75))
    
    return f"""[/Script/Engine.RendererSettings]
r.Streaming.PoolSize={pool_size}
r.Streaming.LimitPoolSizeToVRAM=1
r.bForceCPUAccessToGPUSkinWeights=True
r.GTSyncType=1
r.OneFrameThreadLag=1
r.ShadowQuality=3
r.Shadow.DistanceScale=1.0
r.ViewDistanceScale=1.5
r.TemporalAACurrentFrameWeight=0.2
r.TemporalAASamples=4
r.Tonemapper.Quality=1
r.SceneColorFringeQuality=0
r.DefaultFeature.MotionBlur=0
r.DepthOfFieldQuality=0
"""

def main():
    clear_screen()
    print("=========================================")
    print("  Palworld UE5 Stutter Fix & Optimizer   ")
    print("=========================================\n")
    
    ini_path = get_engine_ini_path()
    
    if not ini_path:
        print("Error: Could not find Palworld Config directory.")
        print("Ensure you have run the game at least once.")
        input("\nPress Enter to exit...")
        return
        
    print(f"Found Engine.ini at: {ini_path}\n")
    
    while True:
        try:
            vram = float(input("Enter your GPU's total VRAM in GB (e.g., 8, 12, 16): "))
            if vram < 2 or vram > 64:
                print("Please enter a realistic VRAM value between 2 and 64.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a number.")

    # Create Backup
    backup_path = ini_path + f".backup_{int(time.time())}"
    shutil.copy2(ini_path, backup_path)
    print(f"\n[OK] Created backup at: {backup_path}")
    
    # Read existing config
    with open(ini_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    # Safely remove old RendererSettings block if it exists
    cleaned_lines = []
    skip = False
    for line in lines:
        stripped = line.strip()
        if stripped == '[/Script/Engine.RendererSettings]':
            skip = True
            continue
        
        # Stop skipping if we hit a new section header
        if skip and stripped.startswith('['):
            skip = False
            
        if not skip:
            cleaned_lines.append(line)
            
    # Remove trailing newlines to keep formatting clean
    while cleaned_lines and cleaned_lines[-1].strip() == '':
        cleaned_lines.pop()
        
    # Append the newly generated settings
    settings_block = build_ue5_settings(vram)
    cleaned_lines.append('\n\n')
    cleaned_lines.append(settings_block)
    
    with open(ini_path, 'w', encoding='utf-8') as f:
        f.writelines(cleaned_lines)
        
    print("\n[SUCCESS] Unreal Engine 5 optimizations have been injected!")
    print(f"Configured Streaming Pool Size to: {max(2048, int((vram * 1024) * 0.75))} MB")
    print("\nEnjoy a smoother Palworld experience. You can safely close this window.")
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()