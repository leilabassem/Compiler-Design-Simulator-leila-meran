// EXPECT: semantic_error
// PURPOSE: semantic errors inside a for-loop header and body (undeclared loop var, float -> int in update)
int s = 0;
float step = 0.5;
for (i = 0; i < 10; s = s + step) {
    s = s + 1;
}
