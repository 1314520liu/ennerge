import cv2
import sys

def connect_rtsp_camera(rtsp_url):
    """
    连接RTSP摄像头并验证连接状态
    
    Args:
        rtsp_url (str): RTSP摄像头的URL地址
    
    Returns:
        bool: 连接成功返回True，失败返回False
    """
    print(f"正在尝试连接摄像头: {rtsp_url}")
    
    # 创建VideoCapture对象
    cap = cv2.VideoCapture(rtsp_url)
    
    # 设置连接超时时间（毫秒）
    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 10000)
    
    # 检查摄像头是否成功打开
    if not cap.isOpened():
        print("❌ 连接失败：无法打开摄像头流")
        return False
    
    # 尝试读取一帧来验证连接
    ret, frame = cap.read()
    
    if ret and frame is not None:
        print("✅ 连接成功！摄像头流正常工作")
        print(f"视频分辨率: {frame.shape[1]}x{frame.shape[0]}")
        
        # 获取视频流信息
        fps = cap.get(cv2.CAP_PROP_FPS)
        if fps > 0:
            print(f"帧率: {fps:.2f} FPS")
        
        # 释放资源
        cap.release()
        return True
    else:
        print("❌ 连接失败：无法读取视频帧")
        cap.release()
        return False

def main():
    # RTSP摄像头地址
    rtsp_url = "rtsp://10.112.7.81:554/live/ch4_1"
    
    print("=== RTSP摄像头连接测试 ===")
    
    try:
        # 尝试连接摄像头
        success = connect_rtsp_camera(rtsp_url)
        
        if success:
            print("\n🎉 摄像头连接测试完成，连接成功！")
            return 0
        else:
            print("\n❌ 摄像头连接测试失败")
            print("请检查：")
            print("1. 网络连接是否正常")
            print("2. RTSP地址是否正确")
            print("3. 摄像头是否在线")
            print("4. 防火墙设置")
            return 1
            
    except Exception as e:
        print(f"\n❌ 程序执行出错: {str(e)}")
        return 1

if __name__ == "__main__":
    sys.exit(main())