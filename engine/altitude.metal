// World-space stratocumulus at two heights, seen through the orbital camera.
float billow(float2 x) {
    float sum=0., k=.52;
    for(int i=0;i<6;i++){
        sum+=noise(x)*k;
        x=float2(1.7*x.x+1.27*x.y,-1.27*x.x+1.7*x.y)+17.;
        k*=.5;
    }
    return smoothstep(.61,.81,sum);
}
float3 highAir(float3 base,float3 p,constant Flight& c){
    float3 ray=normalize(p-c.eye.xyz);
    float3 lit=mix(base,float3(.32,.56,.76),.065+.09*pow(1.-saturate(-ray.y),2.));
    float2 wind=float2(.008,-.004)*c.eye.w;
    for(int i=0;i<2;i++){
        float height=1850.+i*3650.;
        float2 pos=(p.xz+ray.xz*(height-p.y)/min(-.02,ray.y))*.00011+wind+float(i)*43.;
        float2 shade=(p.xz+c.sun.xz/c.sun.y*(height-p.y))*.00011+wind+float(i)*43.;
        float alpha=billow(pos)*smoothstep(0.,550.,height-p.y);
        float silver=1.-billow(pos+c.sun.xz*.066);
        float3 cloud=mix(float3(.59,.706,.767),float3(1.,.975,.90),silver);
        lit*=1.-.24*billow(shade);
        lit=mix(lit,cloud,alpha*(i==0?.74:.54));
    }
    return lit;
}
