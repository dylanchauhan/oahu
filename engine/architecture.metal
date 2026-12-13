struct Building {float4 pos [[position]];float3 p;float4 attr;float u;};
vertex Building houseV(uint i [[vertex_id]],device const float4 *buf [[buffer(1)]], CAM){
    float4 a=buf[i*2];
    float3 p=a.xzy;
    return {project(p,c),p,buf[i*2+1],a.w};
}
fragment float4 houseF(Building v [[stage_in]],CAM,RGB,SHADE){
    float3 p=v.p;
    float seed=v.attr.x,h=v.attr.y,y=p.y-v.attr.z;
    float2 uv=.5+p.xz/c.map.xy;
    float3 ray=normalize(p-c.eye.xyz);
    float3 normal=normalize(cross(dfdx(p),dfdy(p)));
    if(dot(normal,ray)>0.)normal=-normal;
    float nl=dot(normal,c.sun.xyz);
    float3 stone=mix(float3(.76,.67,.54),float3(.45,.52,.54),seed);
    if(v.attr.w>.5)stone=float3(.87,.72,.55);
    float3 color=stone;
    if(v.u<0.){
        float3 top=photo.sample(linearMap,uv).rgb;
        float bit=hash21(floor(p.xz*.21));
        color=mix(stone,top,.51)*(.84+bit*.09);
        if(bit<.06)color*=.84;
    }else{
        float2 cell=float2(v.u/(2.5+seed*1.6),y*round(h/3.25)/h);
        float2 fw=max(fwidth(cell),float2(.008));
        float2 f=fract(cell);
        float k=hash21(floor(cell)+seed*50.);
        float glass=smoothstep(.055-fw.x,.055+fw.x,min(f.x,1.-f.x))*
                    smoothstep(.112-fw.y,.112+fw.y,min(f.y,1.-f.y));
        float3 reflected=reflect(ray,normal);
        float glint=pow(saturate(dot(c.sun.xyz,reflected)),64.);
        float3 pane=mix(float3(.083,.15,.20),float3(.36,.53,.64),.33*seed+.46*k+.18*normal.z)+glint;
        // A reflected horizon and uneven curtain depths break the repetitive facade.
        float horizon=smoothstep(-.15,.23,reflected.y+.034*(k-.5));
        pane=mix(pane,pane*float3(.37,.47,.52)+float3(.22,.22,.235)*horizon,.68);
        if(k>.832) pane=mix(pane,stone,.52);
        if(c.sun.w>.5 && k>.906)pane=mix(pane,float3(1.,.69,.32),.57);
        float wall=seed>.78?.54:.88;
        if(seed<.3)glass=max(glass,smoothstep(.17,.21,min(f.y,1.-f.y)));
        if(seed>.45 && seed<.76) pane*=float3(.68,.77,.75);
        if(v.attr.w>.5 || seed<.34){
            wall=.93;
            if(f.y<.28)pane*=.57;
            pane+=.26*(1.-smoothstep(.018,.025+fw.y,abs(f.y-.37)));
        }
        color=mix(stone,pane,glass*wall);
        if(h>16. && (v.attr.w>.5 || seed<.43)){
            float lip=1.-smoothstep(.038,.058+fw.y,min(f.y,1.-f.y));
            float rail=1.-smoothstep(.009,.015+fw.y,abs(f.y-.34));
            float post=1.-smoothstep(.013,.026+fw.x,min(f.x,1.-f.x));
            float ao=1.-.48*smoothstep(.58,.97,f.y);
            color=mix(color*ao,stone*(1.-.18*smoothstep(.5,1.,f.y)),max(max(lip,post),rail*.77));
        }
        if(h<10.)color=mix(color,stone,.42);
        if(h-y<.7)color=stone*.92;
        color*=.7+.3*smoothstep(-1.,h*.58,y);
    }
    color=directLight(color,nl,.28*occlusion.sample(linearMap,uv).r,c.sun.w)*.92;
    return float4(air(color,p,c),1);
}
