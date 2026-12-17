// EXPECT: ok
// PURPOSE: constant folding + propagation + copy propagation + algebraic simplification + DCE
int a = 2 + 3 * 4;
int b = a * 1 + 0;
int c = b + (10 - 4) * 2;
float f = 1;
f = f * 1 + 2 * 3;
int z = -(8 / 2);
