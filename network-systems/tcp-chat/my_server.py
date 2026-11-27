import socket
import threading
import select
import argparse
import os
import re

class MyServer:
    def __init__(self, host, port, server_listen_num, cache_size, auto_reply):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(server_listen_num) # 设置最大连接数
        self.clients = []
        self.client_threads = []
        self.running = True
        self.cache_size = cache_size
        self.auto_reply = auto_reply
        self.pending_messages = {}  # 存储待回复的消息
        self.lock = threading.Lock() # 线程安全锁
        # 打印服务器信息
        print("服务器信息:")
        print(f"监听地址: {self.host}")
        if self.host == '127.0.0.1':
            print("(本地回环地址，只能本机访问)")
        elif self.host == '0.0.0.0':
            print("(监听所有网络接口)")
        print(f"监听端口: {self.port}")
        print(f"自动回复: {'开启' if auto_reply else '关闭'}")
        print("服务器启动成功！")
    def begin_running(self):
        """开始运行服务器"""
        try:
            if not self.auto_reply:
                reply_thread = threading.Thread(target=self.handle_manual_reply, daemon=True)
                reply_thread.start()
            while self.running:
                try:
                    readable, _, _ = select.select([self.server_socket], [], [], 1)
                    if readable:
                        client_socket, addr = self.server_socket.accept()
                        client_thread = threading.Thread(target=self.handle_client, args=(client_socket, addr))
                        client_thread.start()
                        self.client_threads.append(client_thread)
                except select.error:
                    break
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            print(f"服务器发生异常: {e}")
            self.shutdown()
    def shutdown(self):
        """关闭服务器"""
        self.running = False
        for client_socket in self.clients[:]:
            try:
                client_socket.send("服务器关闭中...".encode('utf-8'))
                client_socket.close()
            except:
                pass
        self.clients.clear()
        try:
            self.server_socket.close()
        except:
            pass
        print("服务器已关闭")
    def handle_client(self, client_socket, addr):
        """处理单个客户端的消息"""
        client_socket.send(f"已连接到服务器！{self.host}:{self.port}".encode('utf-8'))
        print(f"客户端 {addr} 已连接")
        self.clients.append(client_socket)
        try:
            while self.running:
                try:
                    data = client_socket.recv(self.cache_size).decode('utf-8')
                    if not data:
                        break
                    if data.lower() == 'exit': # 退出连接
                        print(f"客户端 {addr} 断开连接")
                        break
                    if data.startswith('file:'): # 接收文件
                        client_filename_raw = data.split(':', 1)[1]
                        client_filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', os.path.basename(client_filename_raw))
                        server_filepath = f"client_{addr}_{client_filename}_saved"
                        print(f"开始接收文件: {client_filename}, 保存路径: {server_filepath}")
                        with open(f"server_data/{server_filepath}", 'wb') as f:
                            while self.running:
                                file_data = client_socket.recv(self.cache_size)
                                if not file_data:
                                    break
                                elif file_data.endswith(b'EOF'):
                                    f.write(file_data[:-3])
                                    break
                                else:
                                    f.write(file_data)
                        print(f"文件 {client_filename} 接收完成")
                        if self.running:
                            try:
                                client_socket.send(f"文件 {client_filename} 接收成功!".encode('utf-8'))
                            except:
                                pass
                    else: # 发送消息
                        print(f"收到来自 {addr} 的消息: {data}")
                        if self.auto_reply: # 自动回复
                            client_socket.send(data.encode('utf-8'))
                        else:
                            # 存储消息等待回复
                            self.pending_messages[addr] = (client_socket, data)
                            print("\n👀待回复的消息:")
                            for client_addr, (_, msg) in self.pending_messages.items():
                                print(f"客户端 {client_addr[1]}: {msg}")
                            print("输入回复:(格式: '端口号 回复内容')")
                except Exception as e:
                    print(f"处理客户端 {addr} 消息时出错: {e}")
                    break
        except Exception as e:
            print(f"客户端 {addr} 发生错误: {e}")
        finally:
            try:
                client_socket.send("服务器正在关闭与您的连接...".encode('utf-8'))
            except:
                pass
            # 清理客户端
            with self.lock:
                if client_socket in self.clients:
                    self.clients.remove(client_socket)
                if addr in self.pending_messages:
                    del self.pending_messages[addr]
            try:
                client_socket.close()
            except:
                pass
            print(f"关闭与客户端 {addr} 的连接")
    def handle_manual_reply(self):
        """处理手动回复"""
        while self.running and not self.auto_reply:
            try:
                user_input = input()
                if not user_input:
                    continue
                if user_input.lower() == "exit":
                    print("服务器收到退出指令，正在关闭...")
                    self.shutdown()
                    break  # 退出输入循环
                try:
                    port_str, message = user_input.split(' ', 1)
                    port = int(port_str)
                    # 匹配对应客户端
                    target_client = None
                    with self.lock:
                        for addr, (client_socket, msg_list) in self.pending_messages.items():
                            if addr[1] == port:# 端口号匹配
                                target_client = (client_socket, addr)
                                break
                    if target_client:
                        client_socket, addr = target_client
                        try:
                            client_socket.send(message.encode('utf-8'))
                            print(f"✅已回复客户端{addr}")
                            # 删除已回复的消息
                            with self.lock:
                                del self.pending_messages[addr]
                        except:
                            print(f"⚠️客户端{addr}可能已断开，无法发送消息")
                    else:
                        print(f"❌找不到端口{port}对应客户端")
                except ValueError:
                    print("输入格式错误！请使用: '端口号 消息内容'")
            except Exception as e:
                print(f"处理输入错误: {e}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', type=str, default='127.0.0.1', help='服务器地址')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口')
    parser.add_argument('--server_listen_num', type=int, default=5, help='最大连接数')
    parser.add_argument('--cache_size', type=int, default=1024, help='接收数据时缓冲区大小')
    parser.add_argument('--auto_reply', action='store_true', help='启用自动回复模式')
    parser.add_argument('--manual_reply', action='store_true', help='启用手动回复模式')
    args = parser.parse_args()
    # default:自动回复
    auto_reply = not args.manual_reply
    server = MyServer(args.host, args.port, args.server_listen_num, args.cache_size, auto_reply)
    server.begin_running()