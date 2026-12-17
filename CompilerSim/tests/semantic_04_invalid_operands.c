// EXPECT: semantic_error
// PURPOSE: '%' with a float operand; division by a literal zero
float f = 5.5;
int a = 10, r;
r = a % f;
r = a / 0;
