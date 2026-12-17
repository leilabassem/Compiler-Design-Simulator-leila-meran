// EXPECT: syntax_error
// PURPOSE: missing closing '}' - error detected at end of input
int i, s = 0;
for (i = 0; i < 5; i = i + 1) {
    s = s + i;
