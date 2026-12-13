#include <metal_stdlib>
using namespace metal;
struct Flight {
    float4 eye, forward, right, up; // w = time, horizontal focal length, roll, shot phase
    float4 map; // metres, grid resolution, region
    float4 sun; // direction, late-light mix
    float4 light; // azimuth of panorama sun, atmosphere length, intensity, fade
    float4 flock,breakers,wind;
};
#define CAM constant Flight &c [[buffer(0)]]
#define DEM texture2d<float> elev [[texture(0)]]
#define RGB texture2d<float> photo [[texture(1)]]
#define ENV texture2d<float> dome [[texture(2)]]
#define SHADE texture2d<float> occlusion [[texture(3)]]
#define CROWN texture2d<float> leaves [[texture(4)]]
constexpr sampler linearMap(filter::linear,address::clamp_to_edge,mip_filter::linear);
constexpr sampler loopMap(filter::linear,s_address::repeat,t_address::clamp_to_edge,mip_filter::linear);
constant float PI=3.14159265;
float hash21(float2 p){
    float3 q=fract(float3(p.xyx)*float3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(float2 p){
    float2 i=floor(p),u=fract(p);
    u=u*u*(3.-2.*u);
    return mix(mix(hash21(i),hash21(i+float2(1,0)),u.x),
               mix(hash21(i+float2(0,1)),hash21(i+1),u.x),u.y);
}
float4 project(float3 p,constant Flight& c){
    float3 v=p-c.eye.xyz;
    float d=dot(v,c.forward.xyz);
    return float4(dot(v,c.right.xyz)*c.forward.w,dot(v,c.up.xyz)*1.7777778*c.forward.w,d-.8,d);
}
float3 direction(float2 p,constant Flight& c){
    return normalize(c.forward.xyz+(p.x*c.right.xyz+p.y*.5625*c.up.xyz)/c.forward.w);
}
float3 air(float3 col,float3 p,constant Flight& c){
    float3 diff=p-c.eye.xyz;
    float d=length(diff), w=c.sun.w;
    float forward=pow(saturate(dot(diff/d,c.sun.xyz)),6.);
    float3 mist=mix(float3(.57,.703,.85),float3(.96,.69,.54),w*.7+forward*.32);
    float rho=d/c.light.y*exp(-max(p.y,0.)*.0005);
    float fog=1.-exp(-rho*(.87+forward));
    return mix(col,mist,saturate(fog))+forward*.055;
}
float3 directLight(float3 rgb,float nl,float shadow,float w){
    float3 ambient=mix(float3(.54,.615,.74),float3(.55,.57,.78),w);
    float3 light=mix(float3(.85,.73,.55),float3(1.08,.62,.34),w);
    return rgb*(ambient+light*(.18+.85*saturate(nl))*(1.-.72*shadow));
}
float3 skyColor(float3 ray,constant Flight& c,texture2d<float> dome){
    float a=atan2(ray.x,-ray.z)-atan2(c.sun.x,-c.sun.z);
    float2 uv=float2(c.light.x+a/(2*PI),.5-asin(clamp(ray.y,-1.,1.))/PI);
    uv.y=min(uv.y,.496);
    float3 sky=dome.sample(loopMap,uv,level(.15)).rgb;
    float ds=max(.000001,1.-dot(c.sun.xyz,ray));
    float halo=.23*exp(-ds*32.)+.24*exp(-ds*350.)+.4*exp(-ds*3200.);
    return sky*(.97-.029*c.sun.w)+float3(1,.76,.44)*halo;
}
