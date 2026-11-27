import random
import argparse

class ErrorDetection:
    def __init__(self):
        self.crc8_polynomial = 0b100000111  # x⁸ + x² + x + 1

    def generate_random_data(self, bits=64):
        """生成随机64位二进制数据"""
        return ''.join(str(random.randint(0, 1)) for _ in range(bits))

    def add_parity_bit(self, data):
        """为每8位数据添加奇偶校验位"""
        result = []
        for i in range(0, len(data), 8):
            byte = data[i:i+8]
            parity_bit = '1' if byte.count('1') % 2 == 0 else '0'  # 奇校验
            result.append(byte + parity_bit)
        return ''.join(result)

    def calculate_crc8(self, data):
        """计算CRC-8校验和"""
        # 将数据转换为整数
        data_int = int(data, 2)
        # 左移8位，为CRC预留空间
        data_int <<= 8
        # 执行CRC除法
        for i in range(len(data)):
            if data_int & (1 << (len(data) + 7 - i)):
                data_int ^= (self.crc8_polynomial << (len(data) - i - 1))
        # 获取余数（CRC值）
        crc = data_int & 0xFF
        return format(crc, '08b')

    def simulate_channel(self, data, error_rate):
        """模拟信道传输，根据错误率翻转比特"""
        result = list(data)
        for i in range(len(result)):
            # 按照错误率随机翻转比特
            if random.random() < error_rate:
                result[i] = '1' if result[i] == '0' else '0'
        return ''.join(result)

    def verify_parity(self, data):
        """验证奇偶校验位"""
        results = []
        for i in range(0, len(data), 9):
            byte = data[i:i+9]
            if len(byte) == 9:
                data_bits = byte[:8]
                parity_bit = byte[8]
                # 计算预期的奇偶校验位
                expected_parity = '1' if data_bits.count('1') % 2 == 0 else '0' # 奇校验
                # 比较实际的奇偶校验位和预期的奇偶校验位
                results.append(('Correct' if parity_bit == expected_parity else 'Incorrect', i//9))
        return results

    def find_error_positions(self, original, received):
        """找出错误位的位置"""
        return [i for i in range(min(len(original), len(received))) if original[i] != received[i]]

    def run_simulation(self, error_rate):
        """运行完整的模拟过程"""
        # 1. 生成随机数据
        original_data = self.generate_random_data()
        print(f"原始数据: {original_data}")
        # 2. 添加奇偶校验位
        data_with_parity = self.add_parity_bit(original_data)
        print(f"添加奇偶校验位后: {data_with_parity}")
        # 3. 计算CRC
        crc = self.calculate_crc8(data_with_parity)
        print(f"CRC校验和: {crc}")
        inital_data = data_with_parity + crc
        print(f"初始数据: {inital_data}")
        # 4. 模拟信道传输
        transmitted_data = self.simulate_channel(data_with_parity + crc, error_rate)
        print(f"传输后的数据: {transmitted_data}")
        # 5. 验证
        received_data = transmitted_data[:-8]  # 移除CRC部分
        received_crc = transmitted_data[-8:]   # 获取接收到的CRC
        # 验证奇偶校验
        parity_results = self.verify_parity(received_data)
        print("\n奇偶校验结果:")
        for status, byte_num in parity_results:
            print(f"字节 {byte_num}: {status}")
        # 验证CRC
        calculated_crc = self.calculate_crc8(received_data)
        crc_passed = calculated_crc == received_crc
        print(f"\nCRC校验结果: {'通过' if crc_passed else '失败'}")
        # 找出错误位置
        error_positions = self.find_error_positions(inital_data, transmitted_data)
        if error_positions:
            print(f"\n错误位位置: {error_positions}")
        else:
            print("\n未检测到错误")
        # 检查是否有未检测到的错误
        undetected_error = False
        if crc_passed and error_positions:
            undetected_error = True
        print(f"\n是否存在未检测到的错误: {'是' if undetected_error else '否'}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="CRC错误检测仿真")
    parser.add_argument(
        '--error_rates', type=str, default="0.05,0.1,0.15",
        help="错误率列表，逗号分隔，比如 0.05,0.1,0.15"
    )
    args = parser.parse_args()
    # 解析错误率列表，转成float数组
    error_rates = [float(e) for e in args.error_rates.split(',')]
    detector = ErrorDetection()
    # 运行三次模拟，使用不同的错误率
    for i, rate in enumerate(error_rates, 1):
        print(f"\n模拟 {i} (错误率: {rate*100}%):")
        print("="*50)
        detector.run_simulation(rate)
        print("="*50)