

# lab2 基于口令的安全身份验证协议实验报告  
周轻扬 2022012166 计24

## 一、实验原理
实现Bellovin-Merritt协议，主要需要实现该协议的以下功能：
- 利用共享口令派生对称密钥保护公钥传输
- 利用RSA公钥加密会话密钥
- 利用DES对称加密保护随机数交换，防止重放攻击
- 通过随机数的相互验证，实现双方身份认证
  
实现能够进行交互的两个进程，具体逻辑分别在server.py和client.py中实现。交互流程如图：
![alt text](image.png)

## 二、实验步骤

### 1. 环境准备
- 安装Python 3和pycryptodome库：
  ```bash
  pip install pycryptodome
  ```
  网络环境：本地回环（localhost），端口4000
  操作系统：Windows 10

### 2. 代码结构说明
- `server.py`：模拟B方，负责接收A方连接并完成认证流程。
- `client.py`：模拟A方，主动连接B方并完成认证流程。
- 两端通过socket进行消息交互，消息内容用json格式传递。

### 3. 具体实验流程

#### **Step 1：A生成RSA密钥对，由共享口令生成加密公钥，发送给B**

**原理说明**：A方首先生成一对RSA密钥对（公钥和私钥），然后用双方约定的口令派生出AES密钥，将公钥加密后通过socket发送给B方，防止公钥在传输过程中被窃听。
`client.py`：
```python
# 生成RSA密钥对
key = RSA.generate(1024)
pubkey_bytes = key.publickey().export_key()
# 用口令派生AES密钥
aeskey = pw2aeskey(pw)
# AES加密公钥
msg = {'pubkey': aes_encrypt(pubkey_bytes, aeskey)}
# 发送给B方
s.send(json.dumps(msg).encode())
print('[A] 发送公钥')
```

#### **Step 2：B用AES解密A的公钥，生成会话密钥，用A的公钥RSA加密后发回A**

- **原理说明**：B方收到A方的加密公钥后，用同样的口令派生AES密钥进行解密，获得A的公钥。然后B方生成一个8字节的会话密钥K_sK_s，用A的公钥加密后发回A方，保证会话密钥只被A方解密。
- `server.py`：

```python
# 解密A的公钥
data = json.loads(conn.recv(4096).decode())
pubkey_bytes = aes_decrypt(data['pubkey'], aeskey)
pubkey = RSA.import_key(pubkey_bytes)
print('[B] 收到A公钥')

# 生成会话密钥并用A公钥加密
session_key = ''.join(random.choices(string.ascii_letters+string.digits, k=8)).encode()
rsa_cipher = PKCS1_OAEP.new(pubkey)
enc_session = rsa_cipher.encrypt(session_key)
msg = {'session': base64.b64encode(enc_session).decode()}
conn.send(json.dumps(msg).encode())
print('[B] 发送会话密钥')
```
#### **Step 3：A用私钥解密会话密钥，生成随机数NA，用会话密钥加密后发给B**

- **原理说明**：A方收到B方发来的加密会话密钥后，用自己的私钥解密得到会话密钥。然后A方生成一个随机数NA，用会话密钥作为DES密钥加密NA，发送给B方。
- **关键代码**（client.py）：

```python
# 解密会话密钥
data = json.loads(s.recv(4096).decode())
enc_session = base64.b64decode(data['session'])
session_key = PKCS1_OAEP.new(key).decrypt(enc_session)
print('[A] 收到会话密钥')

# 生成NA并用DES加密
NA = get_random_bytes(8)
msg = {'na': des_encrypt(NA, session_key)}
s.send(json.dumps(msg).encode())
print('[A] 发送NA')
```


#### **Step 4：B用会话密钥解密NA，生成随机数NB，将NA||NB用DES加密后发回A**

- **原理说明**：B方用会话密钥解密A方发来的NA，生成自己的随机数NB，将NA和NB拼接后用会话密钥加密，发回A方。
- `server.py`：

```python
# 解密NA
data = json.loads(conn.recv(4096).decode())
NA = des_decrypt(data['na'], session_key)
print('[B] 收到NA:', NA)

# 生成NB并加密NA||NB
NB = get_random_bytes(8)
msg = {'nab': des_encrypt(NA+NB, session_key)}
conn.send(json.dumps(msg).encode())
print('[B] 发送NA||NB')
```
#### **Step 5：A解密并校验NA，提取NB，用DES加密NB发回B**

- **原理说明**：A方收到B方发来的加密消息后，用会话密钥解密，校验NA是否与自己生成的一致，若一致则提取NB，并用会话密钥加密NB发回B方。
- `client.py`：

```python
# 解密并校验NA，提取NB
data = json.loads(s.recv(4096).decode())
nab = des_decrypt(data['nab'], session_key)
assert nab[:8] == NA, 'NA校验失败'
NB = nab[8:]
print('[A] 收到NA||NB，校验通过')

# 加密NB发回B
msg = {'nb': des_encrypt(NB, session_key)}
s.send(json.dumps(msg).encode())
print('[A] 发送NB，认证完成！')
```

#### **Step 6：B解密并校验NB，认证完成，双方共享会话密钥**

- **原理说明**：B方收到A方发来的加密NB后，用会话密钥解密，校验NB是否与自己生成的一致，若一致则认证完成，双方可用会话密钥进行后续安全通信。
- `server.py`：

```python
# 解密并校验NB
data = json.loads(conn.recv(4096).decode())
NB_recv = des_decrypt(data['nb'], session_key)
assert NB == NB_recv, 'NB校验失败'
print('[B] NB校验通过，认证完成！')
```

## 三、实验现象

**1. 服务端运行截图：**  
![alt text](image-1.png)

**2. 客户端运行截图：**  
![alt text](image-2.png)

- 实验过程中，A和B通过多轮加密消息交互，最终双方都能正确认证对方身份，并协商出会话密钥。若任意一方篡改消息或密钥，认证过程会中断并报错，体现了协议的安全性。
- 通过socket和加密算法的结合，模拟了真实网络环境下的安全认证过程。协议能有效防止中间人攻击和重放攻击，具有较高的安全性

### 四、影响因素分析
1. 口令复杂度：若共享口令过于简单，容易被暴力破解，影响协议整体安全性。
2. 随机数生成：协议中用到的随机数（如NA、NB、会话密钥）必须足够随机，否则可能被预测，降低安全性。
3. 加密算法强度：RSA密钥长度、AES/DES密钥长度等参数直接影响抗攻击能力。
4. 网络延迟与丢包：本实验在本地回环环境下运行，网络延迟极低。若在真实网络环境下，需考虑消息丢失、重传等问题。