// EXPECT: ok
// PURPOSE: operator precedence, parentheses, unary minus, % on ints, nested for loops and blocks
int a = 7, b = 3, r;
r = a + b * 2 - (a - b) % 3;
r = -(r + 1) * 2;
int i, j, count = 0;
for (i = 0; i < 3; i = i + 1)
    for (j = 0; j < 3; j = j + 1) {
        count = count + i * j;
    }
