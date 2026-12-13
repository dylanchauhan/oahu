using System;
using System.IO;
using System.Linq;
using System.Globalization;
using UnityEngine;
using CesiumForUnity;
using Unity.Mathematics;
var folder = Path.GetDirectoryName(Environment.GetEnvironmentVariable("OAHU_CSV") ?? Path.GetFullPath("../cache/controls.csv"));
var earth = CesiumEllipsoid.WGS84;
var controls = File.ReadAllLines(Path.Combine(folder,"controls.csv")).Select(l=>l.Split(',').Select(n=>double.Parse(n,CultureInfo.InvariantCulture)).ToArray());
var speed = new AnimationCurve(new Keyframe(0,0,.68f,.68f),new Keyframe(.55f,.60f,1.19f,1.19f),new Keyframe(1,1,.52f,.52f));
var lines = new System.Collections.Generic.List<string>();
foreach (var group in controls.GroupBy(p=>(int)p[0])) {
    var k=group.ToArray();
    double3 E(double lon,double lat,double h) => earth.LongitudeLatitudeHeightToCenteredFixed(new double3(lon,lat,h));
    var origin=E(k[0][2],k[0][3],0);
    var east=math.normalize(E(k[0][2]+.00001,k[0][3],0)-origin);
    var up=math.normalize(E(k[0][2],k[0][3],10)-origin);
    var south=math.cross(east,up);
    for(int j=0;j<k[0][1];j++){
        double t=speed.Evaluate((float)(j/(k[0][1]-1)));
        double a=1-t;
        double C(int q)=>a*a*a*k[0][q]+3*a*a*t*k[1][q]+3*a*t*t*k[2][q]+t*t*t*k[3][q];
        double3 local(int q){
            var d=E(C(q),C(q+1),C(q+2))-origin;
            return new double3(math.dot(d,east),C(q+2),math.dot(d,south));
        }
        var eye=local(4);var aim=local(7);
        var values=new double[]{group.Key,j,eye.x,eye.y,eye.z,aim.x,aim.y,aim.z,C(10),C(11)};
        lines.Add(string.Join(",",values.Select(n=>n.ToString("F6",CultureInfo.InvariantCulture))));
    }
}
File.WriteAllLines(Path.Combine(folder,"rail.csv"),lines);
return lines.Count;
