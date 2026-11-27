import socket, json, base64
from Crypto.Cipher import AES, DES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

def pw2aeskey(pw):
    return SHA256.new(pw.encode()).digest()[:16]

def aes_encrypt(msg, key):
    cipher = AES.new(key, AES.MODE_EAX)
    ct, tag = cipher.encrypt_and_digest(msg)# 加密+生成认证标签tag
    return base64.b64encode(cipher.nonce + tag + ct).decode()

def aes_decrypt(msg, key):
    raw = base64.b64decode(msg)
    nonce, tag, ct = raw[:16], raw[16:32], raw[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)# 验证tag是否匹配

def des_encrypt(msg, key):
    cipher = DES.new(key, DES.MODE_ECB)
    pad = 8 - len(msg) % 8# 手动添加padding
    msg += bytes([pad]) * pad
    return base64.b64encode(cipher.encrypt(msg)).decode()

def des_decrypt(msg, key):
    raw = base64.b64decode(msg)
    cipher = DES.new(key, DES.MODE_ECB)
    pt = cipher.decrypt(raw)
    return pt[:-pt[-1]]# 去掉padding

def main():
    pw = 'sharedpw'# 预共享口令
    aeskey = pw2aeskey(pw)# 用口令生成 AES 密钥K_AES
    s = socket.socket()
    s.connect(('localhost', 4000))

    # 步骤1：生成RSA密钥对，AES加密公钥发给B
    key = RSA.generate(1024)# A生成密钥对 (Pub_A, Priv_A)，key=Priv_A
    pubkey_bytes = key.publickey().export_key()# 导出公钥，pubkey_bytes=Pub_A
    msg = {'pubkey': aes_encrypt(pubkey_bytes, aeskey)} # msg=AES(K_AES, Pub_A)
    s.send(json.dumps(msg).encode())
    print('[A] 发送公钥')
    #A → B : AES(K_AES, Pub_A)

    # B → A : RSA_Enc(Pub_A, session_key)
    # 步骤2：接收RSA加密的会话密钥
    data = json.loads(s.recv(4096).decode())
    enc_session = base64.b64decode(data['session'])
    session_key = PKCS1_OAEP.new(key).decrypt(enc_session)# 用私钥Priv_A解密得到会话密钥K_s
    print('[A] 收到会话密钥')
    # 步骤3：生成NA，DES加密发给B
    NA = get_random_bytes(8)
    msg = {'na': des_encrypt(NA, session_key)}
    s.send(json.dumps(msg).encode())
    print('[A] 发送NA')
    # A → B : DES(K_s, NA)

    # B → A : DES(K_s, NA || NB)
    # 步骤5：接收NA||NB，校验NA，提取NB
    data = json.loads(s.recv(4096).decode())
    nab = des_decrypt(data['nab'], session_key)# 用会话密钥K_s解密得到NA||NB
    assert nab[:8] == NA, 'NA校验失败'
    NB = nab[8:]
    print('[A] 收到NA||NB，校验通过')

    # 步骤6：DES加密NB发回B
    msg = {'nb': des_encrypt(NB, session_key)}# 用会话密钥K_s加密NB
    s.send(json.dumps(msg).encode())
    # A → B : DES(K_s, NB)
    print('[A] 发送NB，认证完成！')

if __name__ == '__main__':
    main()