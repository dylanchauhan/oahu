"""Rasterize small title strips only, keeping most of the image open."""
from PIL import Image, ImageFont, ImageDraw, ImageFilter

def card(name,heading,title):
    hero = name=='kualoa'
    im = Image.new('RGBA',(3840,640))
    d=ImageDraw.Draw(im)
    for y,text,font in [(160,heading,ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',48 if hero else 40,index=2)),
                        (350 if hero else 292,title,ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',252 if hero else 108))]:
        d.text((1920 if hero else 230,y),text,font=font,anchor='mm' if hero else 'lm',fill=(255,250,235))
    black=Image.new('RGBA',im.size,(8,20,25,0))
    black.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)))
    black=Image.alpha_composite(black,black)
    black.alpha_composite(im)
    black.save('cache/'+name+'.png')
