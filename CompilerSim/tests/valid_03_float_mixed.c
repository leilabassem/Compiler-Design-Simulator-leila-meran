// EXPECT: ok
// PURPOSE: float/int mixing (int widens to float), multiple declarators, float loop condition
float x = 0.5, step = 1.25, total = 0;
int n = 4, k;
for (k = 0; k < n; k = k + 1) {
    total = total + x * step / 2;
    x = x + 1;
}
total = total + n;
