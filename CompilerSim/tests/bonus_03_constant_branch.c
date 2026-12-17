// EXPECT: ok
// PURPOSE: constant loop condition is folded; a never-executed loop is removed as unreachable
int x = 1, y = 0;
for (y = 5; 1 > 2; y = y + 1) {
    x = x + 1;
}
x = x + y;
