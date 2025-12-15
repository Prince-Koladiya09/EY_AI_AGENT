#!/usr/bin/env python3
"""
setup.py - Quick Setup Script
Automates the setup process for the RFP Sales Agent
"""

import os
import sys
import subprocess
from pathlib import Path


def print_banner():
    """Print setup banner."""
    print("=" * 70)
    print("🎯 RFP SALES AGENT - SETUP WIZARD")
    print("=" * 70)
    print()


def check_python_version():
    """Check Python version."""
    print("🔍 Checking Python version...")
    
    if sys.version_info < (3, 9):
        print("❌ Python 3.9 or higher is required")
        print(f"   Current version: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True


def create_venv():
    """Create virtual environment."""
    print("\n🔧 Setting up virtual environment...")
    
    venv_path = Path("venv")
    
    if venv_path.exists():
        print("⚠️  Virtual environment already exists")
        response = input("   Recreate? (y/n): ")
        if response.lower() != 'y':
            print("   Skipping venv creation")
            return True
        
        import shutil
        shutil.rmtree(venv_path)
    
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to create virtual environment: {e}")
        return False


def get_pip_command():
    """Get pip command based on OS."""
    if sys.platform == "win32":
        return "venv\\Scripts\\pip.exe"
    else:
        return "venv/bin/pip"


def install_dependencies():
    """Install Python dependencies."""
    print("\n📦 Installing dependencies...")
    print("   This may take a few minutes...")
    
    pip_cmd = get_pip_command()
    
    try:
        # Upgrade pip
        subprocess.run([pip_cmd, "install", "--upgrade", "pip"], 
                      check=True, capture_output=True)
        print("   ✓ pip upgraded")
        
        # Install requirements
        subprocess.run([pip_cmd, "install", "-r", "requirements.txt"],
                      check=True)
        print("✅ All dependencies installed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False


def create_env_file():
    """Create .env file from example."""
    print("\n⚙️  Setting up environment configuration...")
    
    env_path = Path(".env")
    
    if env_path.exists():
        print("⚠️  .env file already exists")
        response = input("   Overwrite? (y/n): ")
        if response.lower() != 'y':
            print("   Keeping existing .env file")
            return True
    
    # Copy from example
    example_path = Path(".env.example")
    if not example_path.exists():
        print("❌ .env.example not found")
        return False
    
    with open(example_path, 'r') as f:
        content = f.read()
    
    with open(env_path, 'w') as f:
        f.write(content)
    
    print("✅ .env file created from template")
    
    # Prompt for API key
    print("\n🔑 OpenAI API Key Configuration")
    print("   CrewAI requires an OpenAI API key to function")
    print("   Get your key from: https://platform.openai.com/api-keys")
    
    api_key = input("\n   Enter your OpenAI API key (or press Enter to skip): ").strip()
    
    if api_key:
        # Update .env file
        with open(env_path, 'r') as f:
            content = f.read()
        
        content = content.replace('your_openai_api_key_here', api_key)
        
        with open(env_path, 'w') as f:
            f.write(content)
        
        print("   ✅ API key saved to .env file")
    else:
        print("   ⚠️  Skipped API key setup")
        print("   ℹ️  Remember to add it to .env before running the agent")
    
    return True


def create_directories():
    """Create necessary directories."""
    print("\n📁 Creating directories...")
    
    dirs = [
        "data/output",
        "data/logs"
    ]
    
    for dir_path in dirs:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
    
    print("✅ Directories created")
    return True


def run_tests():
    """Run component tests."""
    print("\n🧪 Running component tests...")
    
    response = input("   Run tests now? (y/n): ")
    if response.lower() != 'y':
        print("   Skipped tests")
        return True
    
    try:
        python_cmd = "venv\\Scripts\\python.exe" if sys.platform == "win32" else "venv/bin/python"
        result = subprocess.run([python_cmd, "test_agent.py"], 
                              capture_output=False)
        return result.returncode == 0
    except Exception as e:
        print(f"⚠️  Test execution failed: {e}")
        return False


def print_next_steps():
    """Print next steps for user."""
    print("\n" + "=" * 70)
    print("✅ SETUP COMPLETE!")
    print("=" * 70)
    
    print("\n📋 Next Steps:")
    print()
    
    # Activation command
    if sys.platform == "win32":
        activate_cmd = "venv\\Scripts\\activate"
    else:
        activate_cmd = "source venv/bin/activate"
    
    print("1. Activate the virtual environment:")
    print(f"   {activate_cmd}")
    print()
    
    # Check .env
    env_path = Path(".env")
    if env_path.exists():
        with open(env_path, 'r') as f:
            content = f.read()
        
        if 'your_openai_api_key_here' in content:
            print("2. ⚠️  Add your OpenAI API key to .env file:")
            print("   Edit .env and replace 'your_openai_api_key_here'")
            print("   Get key from: https://platform.openai.com/api-keys")
            print()
            print("3. Run the agent:")
        else:
            print("2. Run the agent:")
    else:
        print("2. Create .env file and add OpenAI API key")
        print()
        print("3. Run the agent:")
    
    print("   python main.py")
    print()
    
    print("📚 Documentation:")
    print("   - README.md: Complete documentation")
    print("   - test_agent.py: Component tests")
    print("   - main.py: Main entry point")
    print()
    
    print("=" * 70)


def main():
    """Main setup function."""
    print_banner()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Setup steps
    steps = [
        ("Create virtual environment", create_venv),
        ("Install dependencies", install_dependencies),
        ("Create .env file", create_env_file),
        ("Create directories", create_directories),
    ]
    
    for step_name, step_func in steps:
        if not step_func():
            print(f"\n❌ Setup failed at: {step_name}")
            sys.exit(1)
    
    # Optional: Run tests
    run_tests()
    
    # Print next steps
    print_next_steps()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup error: {e}")
        sys.exit(1)