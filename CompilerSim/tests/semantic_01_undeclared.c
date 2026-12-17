// EXPECT: semantic_error
// PURPOSE: use of undeclared variables (in an expression and as an assignment target)
int a = 1;
b = a + 2;
a = a + c;
