// EXPECT: semantic_error
// PURPOSE: narrowing float -> int in an assignment and in an initialiser
int n;
float f = 2.5;
n = f * 2;
int m = 3.14;
