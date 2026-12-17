// EXPECT: ok
// PURPOSE: warnings are not errors - uninitialised read and float equality comparison
int u, v = 2;
float f = 0.1;
v = u + v;
for (f = 0.0; f != 1.0; f = f + 0.5) {
    v = v + 1;
}
