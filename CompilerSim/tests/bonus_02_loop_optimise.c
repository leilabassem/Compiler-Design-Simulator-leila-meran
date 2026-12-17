// EXPECT: ok
// PURPOSE: 3AC for a loop with labels/jumps; optimiser keeps loop-carried values correct
int i, s = 0, k = 3;
for (i = 0; i < 5; i = i + 1) {
    s = s + i * k + 0;
    k = k + 1;
}
s = s * 1;
