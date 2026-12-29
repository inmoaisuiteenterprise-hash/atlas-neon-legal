"""planos.py: reúne todos los planos por partes"""
import importlib,os,glob
from pl import P
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/parte_*.py')): importlib.import_module(os.path.basename(f)[:-3])
