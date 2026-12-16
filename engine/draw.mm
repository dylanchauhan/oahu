// Offscreen, depth-tested Metal rasterizer. Standard output carries raw BGRA frames.
#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <cstdio>
#include <vector>
#include <string>
#include <map>
using namespace std;

static void readBytes(void *ptr,size_t size){
    if(size && fread(ptr,1,size,stdin)!=size){fprintf(stderr,"Incomplete scene\n");exit(1);}
}
static int number(){int v; readBytes(&v,4);return v;}
static id<MTLTexture> texture(id<MTLDevice> d,MTLPixelFormat fmt,int w,int h,bool mapped){
    auto o=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mapped];
    o.storageMode=mapped?MTLStorageModeShared:MTLStorageModePrivate;
    o.usage=mapped?MTLTextureUsageShaderRead:MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
    return [d newTextureWithDescriptor:o];
}
int main(int argc,char** argv){ @autoreleasepool {
    auto device=MTLCreateSystemDefaultDevice();
    if(!device){fprintf(stderr,"A Metal device is required.\n");return 1;}
    auto queue=[device newCommandQueue];
    NSError *error=nil;
    NSMutableString *src=[NSMutableString string];
    for(NSString *file in @[@"light",@"altitude",@"ground",@"architecture",@"life",@"lens"]){
        NSString *path=[NSString stringWithFormat:@"engine/%@.metal",file];
        [src appendString:[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error]];
        [src appendString:@"\n"];
    }
    auto lib=[device newLibraryWithSource:src options:nil error:&error];
    if(!lib){NSLog(@"%@",error);return 2;}
    const auto fmt=MTLPixelFormatBGRA8Unorm;
    auto depthFmt=MTLPixelFormatDepth32Float;
    NSMutableDictionary *ps=[NSMutableDictionary dictionary];
    for(NSString *key in @[@"tile",@"house",@"tree",@"bird",@"sky",@"rider"]){
        auto p=[MTLRenderPipelineDescriptor new];
        p.vertexFunction=[lib newFunctionWithName:[key stringByAppendingString:@"V"]];
        p.fragmentFunction=[lib newFunctionWithName:[key stringByAppendingString:@"F"]];
        p.colorAttachments[0].pixelFormat=fmt;
        p.depthAttachmentPixelFormat=depthFmt;
        ps[key]=[device newRenderPipelineStateWithDescriptor:p error:&error];
        if(!ps[key]){NSLog(@"%@",error);return 3;}
    }
    auto lens=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"resolve"] error:&error];
    if(!lens){NSLog(@"%@",error);return 4;}
    if(argc>1)return 0;
    auto ds=[MTLDepthStencilDescriptor new];
    ds.depthWriteEnabled=YES;ds.depthCompareFunction=MTLCompareFunctionLess;
    auto depthState=[device newDepthStencilStateWithDescriptor:ds];
    int w=number(),h=number();
    auto color=texture(device,fmt,w,h,false),depth=texture(device,depthFmt,w,h,false);
    size_t bytes=w*h*4;
    auto out=[device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    int scenes=number();
    for(int scene=0;scene<scenes;scene++) @autoreleasepool {
        int n=number(),grid=number();
        NSMutableArray *tex=[NSMutableArray array];
        auto cmd=[queue commandBuffer];
        auto blit=[cmd blitCommandEncoder];
        for(int i=0;i<5;i++){
            int x=number(),y=number(),channels=number();
            auto f=channels==1?MTLPixelFormatR8Unorm:channels==2?MTLPixelFormatR16Float:MTLPixelFormatRGBA8Unorm;
            auto t=texture(device,f,x,y,true);
            vector<char> buf(x*y*channels); readBytes(buf.data(),buf.size());
            [t replaceRegion:MTLRegionMake2D(0,0,x,y) mipmapLevel:0 withBytes:buf.data() bytesPerRow:x*channels];
            [blit generateMipmapsForTexture:t]; [tex addObject:t];
        }
        [blit endEncoding];[cmd commit];
        int houses=number();
        auto verts=[device newBufferWithLength:max(32,houses*32) options:MTLResourceStorageModeShared];
        readBytes(verts.contents,houses*32);
        int trees=number();
        auto grove=[device newBufferWithLength:max(16,trees*16) options:MTLResourceStorageModeShared];
        readBytes(grove.contents,trees*16);
        for(int k=0;k<n;k++) @autoreleasepool {
            float camera[40];readBytes(camera,sizeof(camera));
            auto cb=[queue commandBuffer];
            auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
            pass.colorAttachments[0].texture=color;
            pass.colorAttachments[0].loadAction=MTLLoadActionDontCare;
            pass.colorAttachments[0].storeAction=MTLStoreActionStore;
            pass.depthAttachment.texture=depth;
            pass.depthAttachment.clearDepth=1;
            pass.depthAttachment.loadAction=MTLLoadActionClear;
            pass.depthAttachment.storeAction=MTLStoreActionDontCare;
            auto r=[cb renderCommandEncoderWithDescriptor:pass];
            [r setDepthStencilState:depthState];
            [r setVertexBytes:camera length:sizeof(camera) atIndex:0];
            [r setFragmentBytes:camera length:sizeof(camera) atIndex:0];
            for(int i=0;i<5;i++){
                [r setVertexTexture:tex[i] atIndex:i];
                [r setFragmentTexture:tex[i] atIndex:i];
            }
            [r setRenderPipelineState:ps[@"tile"]];
            [r drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:(grid+1)*2 instanceCount:grid];
            if(houses){
                [r setVertexBuffer:verts offset:0 atIndex:1];
                [r setRenderPipelineState:ps[@"house"]];
                [r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:houses];
            }
            if(trees){
                [r setVertexBuffer:grove offset:0 atIndex:1];
                [r setRenderPipelineState:ps[@"tree"]];
                [r drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4 instanceCount:trees];
            }
            [r setRenderPipelineState:ps[@"bird"]];
            [r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:36 instanceCount:14];
            [r setRenderPipelineState:ps[@"rider"]];
            [r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:384 instanceCount:18];
            [r setRenderPipelineState:ps[@"sky"]];
            [r drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            [r endEncoding];
            auto c=[cb computeCommandEncoder];
            [c setComputePipelineState:lens];
            [c setTexture:color atIndex:0];
            [c setBuffer:out offset:0 atIndex:0];
            [c setBytes:camera length:sizeof(camera) atIndex:1];
            [c dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
            [c endEncoding];[cb commit];[cb waitUntilCompleted];
            if(cb.error){NSLog(@"%@",cb.error);return 5;}
            if(fwrite(out.contents,1,bytes,stdout)!=bytes)return 6;
        }
    }
    return 0;
}}
