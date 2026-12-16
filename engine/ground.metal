struct Ground {float4 pos [[position]]; float3 world; float2 uv;};
vertex Ground tileV(uint id [[vertex_id]], uint row [[instance_id]], CAM, DEM){
    float2 uv=float2(id/2,row+id%2)/c.map.z;
    float2 xz=(uv-.5)*c.map.xy;
    float y=elev.sample(linearMap,uv,level(0)).r;
    float3 p=float3(xz.x,y,xz.y);
    return {project(p,c),p,uv};
}
float3 water(float3 p,float3 ray,float3 bed,constant Flight& c,texture2d<float> dome){
    float t=c.eye.w;
    float2 x=p.xz;
    float d=length(p-c.eye.xyz);
    float angle=saturate(-ray.y);
    float detail=1.-smoothstep(900.,5200.,d);
    float2 w=x*float2(.16,.28);
    float a=noise(w*.19+float2(.28,-.16)*t);
    float b=noise(w+float2(.31,.77)*t+2*a);
    float k=noise(w.yx*3.6+float2(.44,-1.14)*t+1.5*b);
    float2 slope=float2(a+b-1.,b*.6+k*.4-.5)*(.08+.16*detail);
    float3 n=normalize(float3(slope.x,1,slope.y));
    float3 r=reflect(ray,n);
    float f=.045+.76*pow(1.-angle,4.);
    float strength=saturate((bed.g-.126)*2.6);
    float foam=smoothstep(.69,.92,min(bed.g,bed.r+.14))*smoothstep(.42,.78,bed.b);
    float3 deep=float3(.015,.16,.255);
    float3 color=mix(deep,float3(.024,.535,.575),strength);
    color=mix(color,float3(.315,.773,.722),smoothstep(.52,.84,bed.g));
    color=mix(color,bed,.23)*.86;
    float swell = sin(dot(x,float2(.102,.147)) + .78*t + 2.2*a);
    color *= 1. + detail*(.041*swell + .085*(noise(x*.033-.11*t)-.5));
    foam *= .68 + .32*smoothstep(-.85,.87,swell);
    float ripples=(a-.5)*.16+(b-.5)*.24+(k-.5)*.11;
    color*=1.+ripples*(detail+.25);
    float3 sky=skyColor(float3(r.x,abs(r.y),r.z),c,dome);
    float glint=saturate(dot(c.sun.xyz,r));
    float3 sun=float3(1,.88,.65);
    float3 reflection=mix(color,sky,f*.86)+sun*(.34*pow(glint,65.)+1.55*pow(glint,840.));
    foam*=.69+.65*ripples;
    if(c.map.w==4. || c.map.w==5.){
        float distanceFromCrest=dot(x-c.breakers.xz,float2(.67,.742))-(t-2.)*6.;
        float phase=distanceFromCrest+6.*noise(.032*x)+3.*a;
        float crest=exp(-abs(phase)*.19)*smoothstep(.14,.62,b+.3*a);
        foam=max(foam,crest);
    }
    reflection=mix(reflection,reflection*float3(.76,.51,.60)+sky*.20,c.sun.w);
    return mix(reflection,float3(.82,.91,.93)*(.96+.25*ripples),saturate(foam));
}
fragment float4 tileF(Ground v [[stage_in]],CAM,RGB,ENV,SHADE,DEM){
    float3 p=v.world;
    float2 uv=v.uv;
    float3 ray=normalize(p-c.eye.xyz);
    float3 rgb=photo.sample(linearMap,uv,bias(-.55)).rgb;
    float2 border=min(uv,1.-uv);
    float edge=min(border.x,border.y);
    bool wide=c.map.w==0.;
    if(p.y<.33 && (!wide || rgb.g<rgb.b)){
        if(rgb.r>.98 || rgb.g<.04)rgb=float3(.025,.135,.23);
        rgb=mix(float3(.025,.135,.23),rgb,smoothstep(.0,.186,edge));
        if(wide)rgb=mix(float3(.025,.135,.23),rgb,smoothstep(.12,.3,rgb.g));
        float3 wet=water(p,ray,rgb,c,dome);
        return float4(wide ? highAir(wet,p,c) : air(wet,p,c),1);
    }
    float2 du=float2(.00048,0);
    float dx=elev.sample(linearMap,uv+du,level(0)).r-elev.sample(linearMap,uv-du,level(0)).r;
    float dz=elev.sample(linearMap,uv+du.yx,level(0)).r-elev.sample(linearMap,uv-du.yx,level(0)).r;
    float3 n=normalize(float3(-dx/(c.map.x*.00096),1,-dz/(c.map.y*.00096)));
    float shadow=occlusion.sample(linearMap,uv).r;
    float foliage=smoothstep(.0,.08,rgb.g-min(rgb.r,rgb.b))*(1.-smoothstep(.43,.65,rgb.g));
    float stone=smoothstep(.26,.8,1.-n.y);
    float light=noise(p.xz*.026+p.y*.012)*.55+noise(p.zx*.19+p.y*.17)*.30+noise(p.xz*.86)*.15;
    float detail=noise(p.xz*1.6+p.y*1.7)-.5;
    float3 lush=max(rgb-float3(.054,.054,.072),.013)*float3(1.16,1.18,1.04);
    lush=mix(lush,float3(.34,.276,.178)*(.61+.8*light),stone*.61);
    rgb=mix(rgb,lush,foliage);
    rgb*=1.+(.13+foliage*.58)*(light-.5)+.17*detail;
    rgb=directLight(rgb,dot(n,c.sun.xyz),shadow,c.sun.w);
    rgb*=wide?.83:.89;
    return float4(wide ? highAir(rgb,p,c) : air(rgb,p,c),1);
}
struct Sky {float4 pos [[position]];float2 uv;};
vertex Sky skyV(uint id [[vertex_id]]){
    float2 xy=float2(id==1?3:-1,id==2?3:-1);
    return {float4(xy,.99999994,1),xy};
}
fragment float4 skyF(Sky v [[stage_in]],CAM,ENV){
    float3 ray=direction(v.uv,c);
    float3 col=skyColor(ray,c,dome);
    if(ray.y<-.001){
        float3 p=c.eye.xyz-ray*c.eye.y/ray.y;
        float3 wet=water(p,ray,float3(.025,.135,.23),c,dome);
        col=mix(col,c.map.w==0. ? highAir(wet,p,c) : air(wet,p,c),smoothstep(.001,.054,-ray.y));
    }
    return float4(col,1);
}
