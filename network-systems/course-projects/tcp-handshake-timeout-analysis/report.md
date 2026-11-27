


          
# 网络编程作业报告
周轻扬 2022012166 计24

## 一、实验方法

本次实验采用Python编程方法，使用Scapy库分析PCAP文件中的TCP连接，识别并列出所有连接建立超时的连接。

#### 1. 实验原理

在TCP协议中，连接建立需要经过三次握手过程：
1. 客户端发送SYN包
2. 服务器回复SYN+ACK包
3. 客户端回复ACK包

连接建立超时主要有两种情况：
- **SYN_TIMEOUT**：客户端发送SYN包后，未收到服务器的SYN+ACK响应
- **SYN_ACK_TIMEOUT**：服务器发送SYN+ACK后，未收到客户端的ACK确认

#### 2. 实现思路
1. 读取PCAP文件中的所有数据包
2. 跟踪每个TCP连接的状态变化：
   - 记录发送SYN包的连接及其时间戳
   - 记录发送SYN-ACK包的连接及其时间戳
   - 标记已完成三次握手的连接
3. 识别未完成握手的连接的两种超时情况并统计相应连接的重传次数
   两种超时情况：
   - SYN超时：发送SYN后未收到SYN-ACK
   - SYN-ACK超时：发送SYN-ACK后未收到ACK
4. 统计各类型超时连接的数量

#### 3. 代码实现
   使用python编写代码，使用Scapy库进行pcap文件解析。源代码见`main.py`。
#### 4. 代码说明
1. **数据结构**：
   - `syn_sent`：记录已发送SYN包的连接，格式为 `(src_ip, src_port, dst_ip, dst_port) -> [timestamp, retries]`
   - `syn_ack_sent`：记录已发送SYN+ACK包的连接，格式同上
   - `established`：记录已成功建立的连接
   - `timeout_connections`：记录所有超时的连接
2. **TCP标志位判断**：
   - SYN包：`tcp_layer.flags & 0x02 and not (tcp_layer.flags & 0x10)`
   - SYN+ACK包：`(tcp_layer.flags & 0x12) == 0x12`
   - ACK包：`tcp_layer.flags & 0x10 and not (tcp_layer.flags & 0x02)`
3. **连接状态跟踪**：
   - 当检测到SYN包时，记录连接信息到`syn_sent`
   - 当检测到SYN+ACK包时，从`syn_sent`移除对应连接，并添加到`syn_ack_sent`
   - 当检测到ACK包时，从`syn_ack_sent`移除对应连接，并添加到`established`
4. **超时判断**：
   - 程序结束时，仍在`syn_sent`中的连接被判定为SYN超时
   - 程序结束时，仍在`syn_ack_sent`中的连接被判定为SYN+ACK超时

## 二、实验结果
![alt text](image.png)
![alt text](image-1.png)
![alt text](image-2.png)
![alt text](image-3.png)
![alt text](image-4.png)
通过运行程序，我们在PCAP文件中找到了220个连接建立超时的连接。这些连接可以分为两类：

1. **SYN_TIMEOUT**：171个连接，表示客户端发送SYN包后未收到服务器响应
2. **SYN_ACK_TIMEOUT**：49个连接，表示服务器发送SYN+ACK后未收到客户端确认

从结果中可以观察到以下特点：
- IP地址`183.173.81.228`频繁出现，既作为源IP也作为目标IP
- 许多连接有重传尝试，重传次数从0到4不等
- 有多个连接尝试连接到常见服务端口，如80（HTTP）、443（HTTPS）、6379（Redis）等

## 三、实验分析

根据程序检测到的连接超时情况，可以初步分析出以下几类可能的网络问题：

1. 防火墙阻断：大量SYN请求未收到服务器响应，可能是由于目标网络或主机设置了防火墙策略，主动丢弃了这些连接请求，导致三次握手无法完成。
2. 服务未开启或拒绝连接：部分目标服务器可能未开启相应服务端口，或者配置为拒绝来自特定源地址的连接，导致连接请求未被处理。
3. 网络拥塞或丢包：部分连接尝试出现多次SYN重传，说明连接请求可能在传输过程中被丢弃或延迟，反映出网络中存在拥堵或质量不稳定的问题。

## 四、总结

通过编程方式分析PCAP文件，成功识别出了所有连接建立超时的TCP连接，相比手动分析更加高效。通过分析这些超时连接，可以了解网络连接中的潜在问题，为网络故障排除、分析提供依据。
