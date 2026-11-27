import socket, json, base64, random, string
from Crypto.Cipher import AES, DES, PKCS1_OAEP
from Crypto.PublicKey import RSA
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

def pw2aeskey(pw):
    return SHA256.new(pw.encode()).digest()[:16]

def aes_encrypt(msg, key):
    cipher = AES.new(key, AES.MODE_EAX)
    ct, tag = cipher.encrypt_and_digest(msg)
    return base64.b64encode(cipher.nonce + tag + ct).decode()

def aes_decrypt(msg, key):
    raw = base64.b64decode(msg)
    nonce, tag, ct = raw[:16], raw[16:32], raw[32:]
    cipher = AES.new(key, AES.MODE_EAX, nonce=nonce)
    return cipher.decrypt_and_verify(ct, tag)

def des_encrypt(msg, key):
    cipher = DES.new(key, DES.MODE_ECB)
    pad = 8 - len(msg) % 8
    msg += bytes([pad]) * pad
    return base64.b64encode(cipher.encrypt(msg)).decode()

def des_decrypt(msg, key):
    raw = base64.b64decode(msg)
    cipher = DES.new(key, DES.MODE_ECB)
    pt = cipher.decrypt(raw)
    return pt[:-pt[-1]]

def main():
    pw = 'sharedpw'# 预共享口令
    aeskey = pw2aeskey(pw)# 用口令生成 AES 密钥K_AES，用于解密A发来的公钥
    s = socket.socket()
    s.bind(('localhost', 4000))
    s.listen(1)
    print('等待A方连接...')
    conn, _ = s.accept()
    print('A方已连接')

    # A → B : AES(K_AES, Pub_A)
    # 步骤1：接收A的AES加密公钥
    data = json.loads(conn.recv(4096).decode())# 用共享AES密钥解密得到A的公钥A_Pub
    pubkey_bytes = aes_decrypt(data['pubkey'], aeskey)
    pubkey = RSA.import_key(pubkey_bytes)
    print('[B] 收到A公钥')

    # 步骤2：生成会话密钥，RSA加密发回
    session_key = ''.join(random.choices(string.ascii_letters+string.digits, k=8)).encode()# 生成会话密钥K_s
    rsa_cipher = PKCS1_OAEP.new(pubkey)
    enc_session = rsa_cipher.encrypt(session_key)# 用A_Pub公钥加密会话密钥K_s
    msg = {'session': base64.b64encode(enc_session).decode()}
    conn.send(json.dumps(msg).encode())
    print('[B] 发送会话密钥')
    # B → A : RSA_Enc(Pub_A, K_s)

    # A → B : DES(K_s, NA)
    # 步骤4：接收A发来的NA
    data = json.loads(conn.recv(4096).decode())
    NA = des_decrypt(data['na'], session_key)# 用会话密钥K_s解密得到NA
    print('[B] 收到NA:', NA)

    # 步骤5：生成NB，发回NA||NB
    NB = get_random_bytes(8)
    msg = {'nab': des_encrypt(NA+NB, session_key)}# 用会话密钥K_s加密NA||NB
    conn.send(json.dumps(msg).encode())
    print('[B] 发送NA||NB')
    # B → A : DES(K_s, NA || NB)

    # A → B : DES(K_s, NB)
    # 步骤6：接收NB并校验
    data = json.loads(conn.recv(4096).decode())
    NB_recv = des_decrypt(data['nb'], session_key)# 用会话密钥K_s解密得到NB
    assert NB == NB_recv, 'NB校验失败'
    print('[B] NB校验通过，认证完成！')

if __name__ == '__main__':
    main()