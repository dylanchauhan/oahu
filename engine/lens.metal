kernel void resolve(texture2d<float,access::read> input [[texture(0)]],
    device uchar4* out [[buffer(0)]],constant Flight& c [[buffer(1)]],uint2 xy [[thread_position_in_grid]]){
    uint w=input.get_width(),h=input.get_height();
    float2 uv=(float2(xy)+.5)/float2(w,h)*2.-1.;
    float3 col=input.read(xy).rgb;
    int2 p=int2(xy),limit=int2(w-1,h-1);
    float3 blur=0.;
    for(int i=0;i<8;i++){
        float a=2.4*i;
        int2 offset=int2(float2(cos(a),sin(a))*(2.+i*1.6)*float(w)/1920.);
        blur+=input.read(uint2(clamp(p+offset,int2(0),limit))).rgb;
    }
    blur*=.125;
    col+=max(blur-.71,0.)*.19;
    float lum=dot(col,float3(.22,.7,.08));
    col=mix(float3(lum),col,1.045);
    col=(col-.4)*1.054+.409;
    col+=float3(-.012,.008,.026)*(1.-lum)+float3(.044,.008,-.037)*lum;
    col*=c.light.z*(1.027-.063*dot(uv,uv));
    col+=.005*(hash21(float2(xy)+fract(c.eye.w)*127.)-.5);
    out[xy.y*w+xy.x]=uchar4(uchar3(saturate(col*c.light.w).bgr*255.+.5),255);
}
