// EXPECT: ok
// PURPOSE: baseline program - declarations, arithmetic, assignment and a for loop
int i, sum = 0;
for (i = 1; i <= 10; i = i + 1) {
    sum = sum + i;
}
