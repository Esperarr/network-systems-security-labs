from scapy.all import *

def find_timeout_connections(pcap_file):
    # 读取PCAP文件
    packets = rdpcap(pcap_file)
    
    # 跟踪连接状态
    syn_sent = {}      # 已发送SYN的连接，格式: (src_ip, src_port, dst_ip, dst_port) -> [timestamp, retries]
    syn_ack_sent = {}  # 已发送SYN-ACK的连接，格式: (src_ip, src_port, dst_ip, dst_port) -> [timestamp, retries]
    established = set() # 已建立的连接
    timeout_conns = [] # 超时的连接
    
    # 统计超时类型计数
    syn_timeout_count = 0
    syn_ack_timeout_count = 0
    
    for pkt in packets:
        if not pkt.haslayer(TCP) or not pkt.haslayer(IP):
            continue
            
        ip = pkt[IP]
        tcp = pkt[TCP]
        src_ip, dst_ip = ip.src, ip.dst
        src_port, dst_port = tcp.sport, tcp.dport
        ts = float(pkt.time)
        
        # SYN包 (客户端发起连接)
        if tcp.flags & 0x02 and not (tcp.flags & 0x10):
            conn = (src_ip, src_port, dst_ip, dst_port)
            # 检查重传
            if conn in syn_sent:
                syn_sent[conn][1] += 1
            else:
                syn_sent[conn] = [ts, 0]
        
        # SYN-ACK包 (服务器响应)
        elif (tcp.flags & 0x12) == 0x12:
            conn = (dst_ip, dst_port, src_ip, src_port)
            rev_conn = (src_ip, src_port, dst_ip, dst_port)
            if conn in syn_sent:
                del syn_sent[conn]
                syn_ack_sent[rev_conn] = [ts, 0]
            # 检查重传
            elif rev_conn in syn_ack_sent:
                syn_ack_sent[rev_conn][1] += 1
        
        # ACK包 (客户端确认)
        elif tcp.flags & 0x10 and not (tcp.flags & 0x02):
            conn = (dst_ip, dst_port, src_ip, src_port)
            if conn in syn_ack_sent:
                established.add(conn)
                del syn_ack_sent[conn]
    
    # 处理SYN超时
    for conn, (_, retries) in syn_sent.items():
        src_ip, src_port, dst_ip, dst_port = conn
        timeout_conns.append({
            "src_ip": src_ip,
            "src_port": src_port,
            "dst_ip": dst_ip,
            "dst_port": dst_port,
            "type": "SYN超时",
            "retries": retries
        })
        syn_timeout_count += 1
    
    # 处理SYN-ACK超时
    for conn, (_, retries) in syn_ack_sent.items():
        src_ip, src_port, dst_ip, dst_port = conn
        timeout_conns.append({
            "src_ip": dst_ip,
            "src_port": dst_port,
            "dst_ip": src_ip,
            "dst_port": src_port,
            "type": "SYN-ACK超时",
            "retries": retries
        })
        syn_ack_timeout_count += 1
    
    return timeout_conns, syn_timeout_count, syn_ack_timeout_count

if __name__ == "__main__":
    pcap_file = "3.pcap"
    timeout_conns, syn_timeout_count, syn_ack_timeout_count = find_timeout_connections(pcap_file)
    print(f"找到 {len(timeout_conns)} 个连接建立超时的连接:")
    print(f"SYN超时: {syn_timeout_count}个")
    print(f"SYN-ACK超时: {syn_ack_timeout_count}个")
    print("\n连接详情:")
    for i, conn in enumerate(timeout_conns, 1):
        print(f"{i}. {conn['src_ip']}:{conn['src_port']} -> {conn['dst_ip']}:{conn['dst_port']} "
              f"(类型: {conn['type']}, 重传次数: {conn['retries']})")