import subprocess
import time
import requests
import json
import threading
import webbrowser

def start_localtunnel():
    """Start localtunnel using npx (no installation needed)"""
    print("🚀 Starting automated public tunnel...")
    
    try:
        # Start localtunnel
        process = subprocess.Popen([
            'npx', 'localtunnel', '--port', '8000'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Read output to get the URL
        for line in process.stdout:
            if 'your url is:' in line.lower():
                url = line.split('your url is:')[-1].strip()
                print(f"\n✅ PUBLIC URL தயார்!")
                print(f"🌐 Mobile Link: {url}/mobile-login/")
                print(f"🖥️ Desktop Link: {url}/simple-reporter/")
                print(f"🔗 Test Link: {url}/mobile-test/")
                print(f"\n🔑 Login: chennaicentral / 123")
                print(f"\n📱 இந்த links-ஐ எந்த மொபைலிலும் பயன்படுத்தலாம்!")
                
                # Auto-open browser
                webbrowser.open(f"{url}/mobile-login/")
                break
                
    except FileNotFoundError:
        print("❌ Node.js/npm இல்லை. மற்றொரு முறையை முயற்சிக்கிறோம்...")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

def start_serveo_tunnel():
    """Start serveo tunnel using SSH"""
    print("🚀 Starting Serveo tunnel...")
    
    try:
        # Start serveo tunnel
        process = subprocess.Popen([
            'ssh', '-R', '80:localhost:8000', 'serveo.net'
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        
        # Read output to get the URL
        for line in process.stdout:
            if 'https://' in line and 'serveo.net' in line:
                url = line.strip().split()[-1]
                print(f"\n✅ PUBLIC URL தயார்!")
                print(f"🌐 Mobile Link: {url}/mobile-login/")
                print(f"🖥️ Desktop Link: {url}/simple-reporter/")
                print(f"🔗 Test Link: {url}/mobile-test/")
                print(f"\n🔑 Login: chennaicentral / 123")
                print(f"\n📱 இந்த links-ஐ எந்த மொபைலிலும் பயன்படுத்தலாம்!")
                break
                
    except Exception as e:
        print(f"❌ Serveo Error: {e}")
        return False
    
    return True

def check_django_server():
    """Check if Django server is running"""
    try:
        response = requests.get('http://localhost:8000', timeout=5)
        return True
    except:
        return False

def main():
    print("🎯 Thanthi TV Mobile Reporter - Automated Public Access")
    print("=" * 60)
    
    # Check Django server
    if not check_django_server():
        print("❌ Django server ஓடவில்லை. முதலில் server start செய்யவும்:")
        print("   python manage.py runserver")
        return
    
    print("✅ Django server detected!")
    
    # Try localtunnel first
    if not start_localtunnel():
        # Try serveo as fallback
        if not start_serveo_tunnel():
            print("\n❌ Automated tunnel setup முடியவில்லை.")
            print("\n📋 Manual முறைகள்:")
            print("1. ngrok: Download from https://ngrok.com/download")
            print("2. npm install -g localtunnel && lt --port 8000")
            print("3. ssh -R 80:localhost:8000 serveo.net")

if __name__ == "__main__":
    main()