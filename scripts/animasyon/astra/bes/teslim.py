"""Karşılaştırma ve her iki filmi aynı EEVEE oturumunda üret."""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
os.environ['TUR']='sabit'
from sabit import sabit,hareket
sabit()
hareket('bes')
