PM={'#5a1fa8':'#8f1a8c','#9a45e6':'#d23fcb','#d79bff':'#ffaef2','#3a1070':'#5e0c58','#3d1080':'#6d1068','#7a2cc8':'#b42aac','#c884ff':'#f58ae6','#b45cff':'#ee62e2','#8d35d6':'#cb38c2','#1f86a8':'#8f1f9c',
'#4a1a90':'#741672','#6f2fb8':'#a82fa2','#a86be0':'#e07cd4','#c27bff':'#f58ae6','#a04be0':'#d646cc','#f0b8ff':'#ffd0f4','#d6a0ff':'#ffb0ee','#0f8f8a':'#7d1a90'}
def purple(s):
    for a,b in PM.items(): s=s.replace(a,b)
    return s
