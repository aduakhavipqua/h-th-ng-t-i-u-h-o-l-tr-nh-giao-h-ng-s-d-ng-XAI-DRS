import subprocess
import sys
import os

def main():
    print("🚀 Đang khởi động Hệ thống Điều phối Thông minh XAI-DRS...")
    print("Vui lòng đợi vài giây để hệ thống kích hoạt giao diện Web (Streamlit)...")
    
    # Lấy đường dẫn tuyệt đối của thư mục chứa file main.py hiện tại
    current_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(current_dir, "streamlit_app.py")
    
    # Kích hoạt subprocess để chạy Streamlit
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", app_path])
    except KeyboardInterrupt:
        print("\n🛑 Đã đóng hệ thống.")

if __name__ == '__main__':
    main()