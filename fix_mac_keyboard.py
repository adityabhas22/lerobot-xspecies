#!/usr/bin/env python3
"""
Mac Keyboard Fix for LeRobot gym_hil

This script fixes the gripper control issue on Mac keyboards by replacing
Ctrl key mappings with Option/Command key mappings that work properly on Mac.

Run this script after installing lerobot and gym_hil to enable gripper controls.
"""

import os
import sys
import shutil
from pathlib import Path


def find_gym_hil_path():
    """Find the gym_hil installation path."""
    try:
        import gym_hil
        return Path(gym_hil.__file__).parent
    except ImportError:
        print("❌ Error: gym_hil not found. Please install it first:")
        print("   pip install -e '.[hilserl]'")
        return None


def backup_file(file_path):
    """Create a backup of the original file."""
    backup_path = file_path.with_suffix(file_path.suffix + '.backup')
    shutil.copy2(file_path, backup_path)
    print(f"📋 Created backup: {backup_path}")
    return backup_path


def apply_mac_keyboard_fix():
    """Apply the Mac keyboard fix to gym_hil."""
    print("🔧 Applying Mac keyboard fix for gym_hil...")
    
    # Find gym_hil installation
    gym_hil_path = find_gym_hil_path()
    if not gym_hil_path:
        return False
    
    intervention_utils_path = gym_hil_path / 'wrappers' / 'intervention_utils.py'
    
    if not intervention_utils_path.exists():
        print(f"❌ Error: {intervention_utils_path} not found")
        return False
    
    print(f"📁 Found gym_hil at: {gym_hil_path}")
    print(f"📝 Editing: {intervention_utils_path}")
    
    # Create backup
    backup_path = backup_file(intervention_utils_path)
    
    try:
        # Read the file
        with open(intervention_utils_path, 'r') as f:
            content = f.read()
        
        # Track if any changes were made
        original_content = content
        
        # Apply fixes for key press events
        content = content.replace(
            'elif key == keyboard.Key.ctrl_r:',
            'elif key == keyboard.Key.alt_r or key == keyboard.Key.cmd_r:'
        )
        content = content.replace(
            'elif key == keyboard.Key.ctrl_l:',
            'elif key == keyboard.Key.alt or key == keyboard.Key.alt_l or key == keyboard.Key.cmd or key == keyboard.Key.cmd_l:'
        )
        
        # Apply fixes for key release events
        content = content.replace(
            '                elif key == keyboard.Key.ctrl_r:',
            '                elif key == keyboard.Key.alt_r or key == keyboard.Key.cmd_r:'
        )
        content = content.replace(
            '                elif key == keyboard.Key.ctrl_l:',
            '                elif key == keyboard.Key.alt or key == keyboard.Key.alt_l or key == keyboard.Key.cmd or key == keyboard.Key.cmd_l:'
        )
        
        # Update help text
        content = content.replace(
            'print("  Right Ctrl and Left Ctrl: Open and close gripper")',
            'print("  Right Option/Command: Open gripper")\n        print("  Left Option/Command: Close gripper")'
        )
        
        # Check if changes were made
        if content == original_content:
            print("⚠️  No changes needed - file may already be fixed or doesn't contain expected patterns")
            return True
        
        # Write back the modified content
        with open(intervention_utils_path, 'w') as f:
            f.write(content)
        
        print("✅ Mac keyboard fix applied successfully!")
        print()
        print("🎮 New keyboard controls:")
        print("  - Spacebar: Hold to enable control (intervention mode)")
        print("  - Arrow keys: Move in X-Y plane")
        print("  - Shift / Right Shift: Move up/down (Z axis)")
        print("  - Left Option ⌥ or Left Command ⌘: Close gripper")
        print("  - Right Option ⌥ or Right Command ⌘: Open gripper")
        print("  - Enter: End episode with SUCCESS")
        print("  - ESC: Exit")
        print()
        print("🔄 To revert changes, restore from backup:")
        print(f"   cp {backup_path} {intervention_utils_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error applying fix: {e}")
        print(f"🔄 Restoring from backup...")
        try:
            shutil.copy2(backup_path, intervention_utils_path)
            print("✅ Backup restored successfully")
        except Exception as restore_error:
            print(f"❌ Error restoring backup: {restore_error}")
        return False


def main():
    """Main function."""
    print("🍎 LeRobot Mac Keyboard Fix")
    print("=" * 40)
    
    if apply_mac_keyboard_fix():
        print()
        print("🚀 You can now run LeRobot with working gripper controls!")
        print("   python -m lerobot.rl.gym_manipulator --config_path config/hil.json")
    else:
        print()
        print("❌ Fix failed. Please check the error messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
