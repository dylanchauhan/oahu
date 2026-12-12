// Shared-memory Metal to raw BGRA. Each invocation is a single shot.
#import <Metal/Metal.h>
#import <Foundation/Foundation.h>
#include <cstdio>
#include <vector>
int main(int argc,char** arg) { @autoreleasepool {
    if(argc!=5) return 2;
    int frames=atoi(arg[2]),w=atoi(arg[3]),h=atoi(arg[4]);
    auto device=MTLCreateSystemDefaultDevice();
    NSError *err=nil;
    NSString *source=[NSString stringWithContentsOfFile:@"shaders/flight.metal" encoding:NSUTF8StringEncoding error:&err];
    auto lib=[device newLibraryWithSource:source options:nil error:&err];
    if(!lib){NSLog(@"%@",err);return 1;}
    auto kernel=[lib newFunctionWithName:[NSString stringWithUTF8String:arg[1]]];
    auto pipeline=[device newComputePipelineStateWithFunction:kernel error:&err];
    if(!pipeline){NSLog(@"%@",err);return 1;}
    auto q=[device newCommandQueue];
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm width:w height:h mipmapped:NO];
    desc.storageMode=MTLStorageModeShared;
    auto tex=[device newTextureWithDescriptor:desc];
    std::vector<unsigned char> input(w*h*4);
    if(fread(input.data(),1,input.size(),stdin)!=input.size()) return 3;
    [tex replaceRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0 withBytes:input.data() bytesPerRow:w*4];
    const int bytes=3840*2160*4;
    auto output=[device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
    for(int i=0;i<frames;i++) @autoreleasepool {
        float u=frames>1?float(i)/(frames-1):.5f;
        auto cmd=[q commandBuffer];
        auto c=[cmd computeCommandEncoder];
        [c setComputePipelineState:pipeline];
        [c setTexture:tex atIndex:0];
        [c setBuffer:output offset:0 atIndex:0];
        [c setBytes:&u length:4 atIndex:1];
        [c dispatchThreads:MTLSizeMake(3840,2160,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
        [c endEncoding];[cmd commit];[cmd waitUntilCompleted];
        if(cmd.error || fwrite(output.contents,1,bytes,stdout)!=bytes) return 4;
    }
    return 0;
}}
