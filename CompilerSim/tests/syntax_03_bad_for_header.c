// EXPECT: syntax_error
// PURPOSE: malformed for-loop header (commas instead of semicolons)
int i, s = 0;
for (i = 0, i < 5, i = i + 1) {
    s = s + i;
}
