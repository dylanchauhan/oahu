struct Tree{float4 pos [[position]];float2 uv;float3 p;float id;};
vertex Tree treeV(uint i [[vertex_id]],uint j [[instance_id]],device const float4 *grove [[buffer(1)]],CAM){
    float4 v=grove[j]; float3 p=v.xyz;
    float seed=fract(float(j)*.618034);
    float2 uv=float2(i%2,i/2);
    float3 dir=normalize(c.eye.xyz-p);
    float3 right=normalize(cross(float3(0,1,0),dir));
    p.y+=v.w*.55;
    p+=(right*(uv.x-.5)-cross(dir,right)*(uv.y-.5))*v.w*2.65;
    float4 proj=project(p,c);
    if(proj.w>4500.)proj=float4(2,2,2,1);
    return {proj,uv,v.xyz,seed};
}
fragment float4 treeF(Tree v [[stage_in]],CAM,CROWN,RGB,SHADE){
    float2 uv=.5+v.p.xz/c.map.xy;
    float4 crown=leaves.sample(linearMap,float2((floor(v.id*4.)+v.uv.x)*.25,v.uv.y));
    if(crown.a<.46)discard_fragment();
    float3 land=photo.sample(linearMap,uv,level(1.)).rgb;
    float shade=occlusion.sample(linearMap,uv,level(.5)).r;
    float3 col=mix(float3(.108,.193,.057),float3(.304,.414,.108),v.id*.56+.38*crown.r);
    col=mix(col,land,.54)*(.7+.35*v.id);
    col*=.28+crown.r*1.14;
    col=directLight(col,.6,shade,c.sun.w);
    return float4(air(col,v.p,c),1);
}
struct Animal{float4 pos [[position]];float3 color;};
vertex Animal birdV(uint i [[vertex_id]],uint j [[instance_id]],CAM){
    float t=c.eye.w;
    float seed=hash21(float2(j,2));
    float side=i>=18?1.:-1.;
    float q=float((i/6)%3);
    uint k=i%6;
    float u=(q+float(k==1||k==4||k==5))/3.;
    float v=float(k==2||k==3||k==5);
    float phase=sin(10*t+seed*35.)*.41+.13;
    float3 d=normalize(float3(c.wind.x,0,c.wind.y));
    float3 lat=float3(d.z,0,-d.x);
    float3 p=c.flock.xyz+d*(t*12.-seed*36.)+lat*(float(j)-6.)*2.1;
    p.y+=seed*7.+sin(t+j)*.8;
    p+=c.flock.w*(lat*side*u*.86+float3(0,phase*u-.15*u*u,0)+d*(.24*v*(1.-u*u)-.32*u*u));
    return {project(p,c),mix(float3(.07,.084,.088),float3(.85,.84,.785),seed*.83)};
}
fragment float4 birdF(Animal v [[stage_in]]){return float4(v.color,1);}
vertex Animal riderV(uint i [[vertex_id]],uint j [[instance_id]],CAM){
    // A moving board, crouched figure and two banks of paddlers.
    float seed=hash21(float2(j,8));
    float t=c.eye.w;
    float3 d=float3(.742,0,-.67),n=float3(.67,0,.742);
    float3 origin=c.breakers.xyz+d*(float(j)-8.)*5.8+n*((t-2.)*6.);
    bool standing=(j%5)==0;
    if(!standing)origin-=n*(10.+20.*seed+4.*t);
    origin.y+=.34+.13*sin(3.*t+j);
    uint part=i/48,segment=(i/6)%8,k=i%6;
    float a=.785398*(segment+float(k==1||k==4||k==5));
    float f=float(k==2||k==3||k==5);
    float3 p=float3(0),rgb=float3(.84,.36+.52*seed,.18+.76*seed);
    if(part==0){
        p=float3(.32*cos(a),.08*f,1.23*sin(a));
    }else{
        float sign=(part%2)==0?-1.:1.;
        float3 start,end;float radius=.085;
        rgb=float3(.42,.224,.137);
        if(part<=2){start=float3(.1*sign,.73,0);end=float3(.14*sign,.1,.38*sign);}
        else if(part<=4){start=float3(.14*sign,1.17,.14);end=float3(.61*sign,.92,.19);radius=.058;}
        else if(part==5){start=float3(0,.65,0);end=float3(0,1.23,.15);radius=.193;rgb=float3(.09,.12,.13);}
        else {start=float3(0,1.2,.16);end=float3(0,1.44,.18);radius=.122;if(part==7){start.y=1.39;rgb*=.18;}}
        p=mix(start,end,f)+float3(cos(a),0,sin(a))*radius;
        if(!standing)p=float3(p.x,.225+p.z*.35,p.y-.77);
    }
    float3 world=origin+d*p.x+n*p.z+float3(0,p.y,0);
    return {c.breakers.w>0?project(world,c):float4(2,2,2,1),rgb};
}
fragment float4 riderF(Animal a [[stage_in]]){return float4(a.color,1);}
