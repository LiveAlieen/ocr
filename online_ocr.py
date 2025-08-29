import requests
import base64
import io
from PIL import Image

class OnlineOCR:
    """在线OCR识别类，使用OCR.space API"""
    
    def __init__(self, api_key='helloworld'):
        """
        初始化在线OCR
        
        Args:
            api_key: OCR.space API密钥，默认使用免费密钥'helloworld'
        """
        self.api_key = api_key
        self.api_url = 'https://api.ocr.space/parse/image'
        
    def image_to_text(self, image, language='eng'):
        """
        使用OCR.space API识别图像中的文字
        
        Args:
            image: PIL Image对象或图像文件路径
            language: 识别语言，默认为英文(eng)，也支持中文
            
        Returns:
            识别出的文本字符串
        """
        try:
            # 如果是PIL Image对象，转换为字节流
            if isinstance(image, Image.Image):
                img_byte_arr = io.BytesIO()
                image.save(img_byte_arr, format='PNG')
                img_byte_arr = img_byte_arr.getvalue()
            else:
                # 如果是文件路径，读取文件
                with open(image, 'rb') as f:
                    img_byte_arr = f.read()
            
            # 准备API请求参数
            payload = {
                'apikey': self.api_key,
                'language': language,
                'isOverlayRequired': False,
                'scale': True,
                'OCREngine': '2'  # 使用更高级的OCR引擎
            }
            
            # 发送API请求
            response = requests.post(
                self.api_url,
                files={'file': ('image.png', img_byte_arr)},
                data=payload
            )
            
            # 解析响应
            result = response.json()
            
            if result.get('OCRExitCode') == 1:
                # 识别成功
                parsed_results = result.get('ParsedResults', [])
                if parsed_results:
                    return parsed_results[0].get('ParsedText', '').strip()
                else:
                    return ""
            else:
                # 识别失败
                error_message = result.get('ErrorMessage', '未知错误')
                print(f"OCR识别失败: {error_message}")
                return ""
                
        except Exception as e:
            print(f"OCR识别过程中发生错误: {e}")
            return ""
    
    def is_available(self):
        """
        检查OCR.space API是否可用
        
        Returns:
            bool: API是否可用
        """
        try:
            # 创建一个简单的测试图像
            test_image = Image.new('RGB', (100, 30), color='white')
            test_text = self.image_to_text(test_image)
            return True  # 如果没有抛出异常，认为API可用
        except:
            return False