import requests
import json
import time
import random
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer

# 生成模拟数据的函数
def generate_subway_data():
    # 地铁线路和站点信息
    lines = {
        "1号线": ["莘庄", "外环路", "莲花路", "锦江乐园", "上海南站", "漕宝路", 
                  "上海体育馆", "徐家汇", "衡山路", "常熟路", "陕西南路", 
                  "黄陂南路", "人民广场", "新闸路", "汉中路", "中山北路", 
                  "延长路", "马戏城", "共康路", "通河新村", "呼兰路", 
                  "共富新村", "宝安公路", "友谊西路", "富锦路"],
        "2号线": ["徐泾东", "虹桥火车站", "虹桥2号航站楼", "淞虹路", "北新泾", 
                  "威宁路", "娄山关路", "中山公园", "江苏路", "静安寺", 
                  "南京西路", "人民广场", "南京东路", "陆家嘴", "东昌路", 
                  "世纪大道", "上海科技馆", "世纪公园", "龙阳路", "张江高科"]
    }
    
    # 生成当前时间
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 生成每个站点的拥挤度数据
    data = []
    for line_name, stations in lines.items():
        for station in stations:
            # 随机生成拥挤度（工作日早晚高峰拥挤度更高）
            hour = datetime.now().hour
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # 早晚高峰
                crowding = random.randint(60, 95)
            else:
                crowding = random.randint(10, 70)
                
            # 根据拥挤度确定状态
            if crowding < 50:
                status = "轻度拥挤"
                status_color = "green"
            elif crowding < 80:
                status = "中度拥挤"
                status_color = "yellow"
            else:
                status = "高度拥挤"
                status_color = "red"
                
            data.append({
                "line": line_name,
                "station": station,
                "crowding_degree": crowding,
                "status": status,
                "status_color": status_color,
                "update_time": current_time,
                "passenger_flow": random.randint(500, 5000)
            })
    
    return data

# 本地测试服务器
class LocalTestServer(BaseHTTPRequestHandler):
    def _set_response(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        
        # 解析并显示接收到的数据
        try:
            data = json.loads(post_data.decode('utf-8'))
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 本地服务器收到数据：")
            print(f"共接收 {len(data)} 条记录")
            print("第一条记录示例：", data[0] if data else "无数据")
        except:
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 收到数据，但解析失败")
        
        # 返回成功响应
        self._set_response()
        response = {"status": "success", "message": "数据已接收", "received_count": len(data)}
        self.wfile.write(json.dumps(response).encode('utf-8'))

# 启动本地测试服务器
def start_local_test_server():
    server_address = ('', 8000)  # 在本地8000端口启动服务器
    httpd = HTTPServer(server_address, LocalTestServer)
    print(f"本地测试服务器已启动，地址：http://localhost:8000")
    print("可以使用此地址进行测试，网页部署后再更换为正式网址")
    return httpd

# 自动导入数据的函数
def auto_import_data(target_url, interval=60):
    """
    自动生成数据并导入到目标网址
    :param target_url: 接收数据的网址
    :param interval: 数据更新间隔（秒），默认60秒
    """
    print(f"\n开始自动数据导入，目标网址：{target_url}")
    print(f"数据更新间隔：{interval}秒")
    print("按Ctrl+C停止程序")
    
    try:
        while True:
            # 1. 生成数据
            subway_data = generate_subway_data()
            print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 生成新数据，共{len(subway_data)}条记录")
            
            # 2. 发送数据到目标网址
            try:
                response = requests.post(
                    target_url,
                    headers={"Content-Type": "application/json"},
                    data=json.dumps(subway_data, ensure_ascii=False)
                )
                
                if response.status_code == 200:
                    print("数据导入成功！")
                else:
                    print(f"数据导入失败，状态码：{response.status_code}")
                    print(f"错误信息：{response.text}")
            
            except Exception as e:
                print(f"发送数据时发生错误：{str(e)}")
            
            # 3. 等待下一次更新
            time.sleep(interval)
            
    except KeyboardInterrupt:
        print("\n程序已停止")

# 主程序
if __name__ == "__main__":
    # 选择运行模式
    print("请选择运行模式：")
    print("1. 本地测试（网页未部署时使用）")
    print("2. 正式运行（网页已部署，使用实际网址）")
    
    choice = input("请输入1或2：")
    
    if choice == "1":
        # 本地测试模式：启动测试服务器并发送数据到本地
        server = start_local_test_server()
        # 在后台运行服务器
        import threading
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        
        # 发送数据到本地服务器
        auto_import_data("http://localhost:8000", interval=60)
        
        # 停止服务器（当主程序结束时）
        server.shutdown()
        
    else:
        # 正式运行模式：使用实际网址
        # 请将此处的URL替换为您要导入数据的实际网址
        TARGET_URL = input("请输入目标网址：")
        
        # 启动自动导入（每60秒更新一次数据）
        auto_import_data(TARGET_URL, interval=60)
    