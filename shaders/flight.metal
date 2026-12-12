#include <metal_stdlib>
using namespace metal;
constexpr sampler s(coord::normalized, address::clamp_to_edge,filter::linear);
#define CAMERA texture2d<float> image [[texture(0)]],device uchar4* out [[buffer(0)]],constant float& t [[buffer(1)]],uint2 xy [[thread_position_in_grid]]
float2 screen(uint2 p){return (float2(p)+.5)/float2(3840,2160)-.5;}
uchar4 film(float3 c,float2 p){
    c=(c-.45)*1.035+.457;
    c*=1.02-.14*dot(p,p);
    return uchar4(uchar3(saturate(c.bgr)*255+.5),255);
}
float2 uv(float3 p){return p.xz/float2(81.5,58.2)+.5;}
kernel void island(CAMERA){
    float2 q=screen(xy);
    float f=1-pow(1-t,3.0);
    float a=.44-.68*t;
    float3 target=float3(15*(1-f),0,21*(1-f)+2*f);
    float3 eye=target+float3(sin(a)*(12+22*f),12+54*f,cos(a)*(12+22*f));
    float3 forward=normalize(target-eye);
    float3 right=normalize(cross(forward,float3(0,1,0)));
    float3 ray=forward+.92*(right*q.x*1.77778-cross(right,forward)*q.y);
    // Follow the view ray from the highest possible terrain to sea level.
    float3 step=ray/(-ray.y);
    float3 sea=eye+step*eye.y;
    float3 p=sea;
    float z=0;
    for(int i=0;i<6;i++){
        z=image.sample(s,uv(p)).a*2.45;
        p=sea-step*z;
    }
    float2 st=uv(p);
    float4 tex=image.sample(s,st);
    float2 edge=min(st,1-st);
    float3 water=mix(float3(.032,.095,.18),float3(.11,.23,.34),saturate(.5-q.y-.38*q.x));
    float slope=image.sample(s,st+float2(.00055,0)).a-image.sample(s,st-float2(.00055,0)).a;
    float3 land=tex.rgb*float3(1.21,1.19,1.08)*clamp(1.+slope*2.,.76,1.25);
    // Use a chromatic shoreline matte so the ocean continues beyond the tile.
    float coverage=smoothstep(.15,.37,max(tex.g,tex.r)+z*.5);
    float3 c=mix(water,land,coverage*smoothstep(.001,.024,min(edge.x,edge.y)));
    c+=float3(.14,.12,.08)*pow(saturate(.48-q.y*.69-q.x*.45),4.0);
    out[xy.y*3840+xy.x]=film(c,q);
}
void still(texture2d<float> im,device uchar4 *o,uint2 p,float2 center,float width){
    float2 q=screen(p);
    float2 st=center+q*width*float2(1,.5625*float(im.get_width())/im.get_height());
    o[p.y*3840+p.x]=film(im.sample(s,st).rgb,q);
}
kernel void hyatt(CAMERA){still(image,out,xy,float2(.46+.12*t,.54-.07*t),.87-.15*t);}
kernel void city(CAMERA){float f=1-pow(1-t,1.65);still(image,out,xy,float2(.355+.113*f,.663-.167*f),.43+.388*f);}
kernel void shop(CAMERA){still(image,out,xy,float2(.48+.036*t,.418+.034*t),.969-.091*t);}
kernel void ice(CAMERA){still(image,out,xy,float2(.46+.06*t,.55-.024*t),.75+.14*t);}
