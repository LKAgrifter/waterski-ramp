SetFactory("OpenCASCADE");
Geometry.OCCTargetUnit = "MM";
General.Terminal = 1;
Merge "../../step/Coupler_Assembly.step";
hub() = Volume In BoundingBox{-21,-21,42,21,21,101};
sh()  = Volume In BoundingBox{-13,-13,-103,13,13,42};
Recursive Delete { Volume{hub(), sh()}; }
v() = Volume{:};
Physical Volume("PART") = {v()};
Mesh.ElementOrder = 2;
Mesh.MeshSizeMax = 1.25;
Mesh.MeshSizeMin = 0.25;
Mesh.MeshSizeFromCurvature = 16;
Mesh.Optimize = 1;
Mesh.SecondOrderLinear = 1;
Mesh.SaveAll = 0;
Mesh 3;
Save "link_mesh.inp";
