# -*- coding: utf-8 -*-
import os, io
D = os.path.dirname(os.path.abspath(__file__))
tpl = io.open(os.path.join(D,'template.html'), encoding='utf-8').read()
data = io.open(os.path.join(D,'data.js'), encoding='utf-8').read()
out = tpl.replace('__DATA__', '<script>\n' + data + '</script>')
p = os.path.join(D, '教学模拟案例1-台账自动化实训台.html')
io.open(p,'w',encoding='utf-8').write(out)
print('built:', p, round(os.path.getsize(p)/1024,1), 'KB')
