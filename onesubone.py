from Crypto.Cipher import DES
import base64
import sys
import re

def decrypt_qrcode_password(encrypted_base64):
    """
    解密离线验证二维码中的加密密码
    
    Args:
        encrypted_base64 (str): 从URL中提取的加密字符串
        
    Returns:
        str: 解密后的明文密码
    """
    try:
        # 固定密钥（与Java代码一致）
        key_str = "yide_des_cipher"
        key = key_str.encode('utf-8')[:8]  # DES密钥只使用前8个字节
        
        # Base64解码
        encrypted_bytes = base64.b64decode(encrypted_base64)
        
        # 创建DES解密器（ECB模式，与Java默认一致）
        cipher = DES.new(key, DES.MODE_ECB)
        
        # 解密
        decrypted_bytes = cipher.decrypt(encrypted_bytes)
        
        # 去除PKCS5填充
        padding_length = decrypted_bytes[-1]
        # 验证填充是否有效
        if padding_length < 1 or padding_length > 8:
            raise ValueError("Invalid padding")
        
        # 移除填充字节
        decrypted_bytes = decrypted_bytes[:-padding_length]
        
        return decrypted_bytes.decode('utf-8')
        
    except Exception as e:
        print(f"解密失败: {e}")
        return None

def extract_and_decrypt_from_url(url):
    """
    从URL中提取加密部分并解密
    
    Args:
        url (str): 完整的二维码URL
        
    Returns:
        tuple: (加密字符串, 站点ID, 解密结果) 或 None
    """
    # 正则表达式匹配URL中的加密部分和站点ID
    pattern = r"yide_bp_pwd:([^:]+):([^:\s]+)"
    match = re.search(pattern, url)
    
    if not match:
        print("错误：URL格式不正确，未找到加密数据")
        return None
    
    encrypted_str = match.group(1)
    site_id = match.group(2)
    
    print(f"提取到的加密字符串: {encrypted_str}")
    print(f"提取到的站点ID: {site_id}")
    
    # 解密
    decrypted_result = decrypt_qrcode_password(encrypted_str)
    
    return encrypted_str, site_id, decrypted_result

def main():
    """
    主函数：从命令行参数或用户输入获取URL并解密
    """
    # 检查命令行参数
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        # 如果没有命令行参数，提示用户输入
        url = input("请输入完整的二维码URL: ").strip()
    
    if not url:
        print("错误：请输入有效的URL")
        return
    
    print(f"输入的URL: {url}")
    print("-" * 50)
    
    # 提取并解密
    result = extract_and_decrypt_from_url(url)
    
    if result:
        encrypted_str, site_id, decrypted_result = result
        print("-" * 50)
        if decrypted_result:
            print(f"✓ 解密成功!")
            print(f"解密结果: {decrypted_result}")
        else:
            print("✗ 解密失败")

if __name__ == "__main__":
    main()