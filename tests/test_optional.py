from PIL import Image
from snapforge.services.ocr import OCRService
from snapforge.services.qr import QRService

def test_optional_status_never_crashes():
    assert isinstance(OCRService.status()[0], bool); assert isinstance(QRService.status()[0], bool)

def test_qr_without_provider_safe():
    assert isinstance(QRService.decode(Image.new('RGB',(20,20),'white')), str)
