SetFactory("OpenCASCADE");
Geometry.OCCTargetUnit = "MM";
General.Terminal = 1;
Merge "../../step/Coupler_Assembly.step";
lk() = Volume In BoundingBox{-27,-27,-21,27,27,66};
sh() = Volume In BoundingBox{-13,-13,-103,13,13,42};
Recursive Delete { Volume{lk(), sh()}; }
v() = Volume{:};
Physical Volume("PART") = {v()};
Mesh.ElementOrder = 2;
Mesh.MeshSizeMax = 1.0;
Mesh.MeshSizeMin = 0.2;
Mesh.MeshSizeFromCurvature = 16;
Mesh.Optimize = 1;
Mesh.SecondOrderLinear = 1;
Mesh.SaveAll = 0;
Mesh 3;
Save "hub_mesh.inp";
