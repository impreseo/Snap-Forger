from pathlib import Path
from PIL import Image
from snapforge.services.capture import CaptureService
from snapforge.core.history import CaptureRecord

def test_filename_safe():
    n=CaptureService.filename('Shot_{date}_{time}', 'PNG'); assert n.endswith('.png'); assert ':' not in n

def test_save_collision(tmp_path):
    im=Image.new('RGB',(20,10),'white'); a=CaptureService.save(im,tmp_path,'same','PNG'); b=CaptureService.save(im,tmp_path,'same','PNG'); assert a!=b and a.exists() and b.exists()

def test_record():
    r=CaptureRecord('x','now',10,20,'Region'); assert r.width==10
