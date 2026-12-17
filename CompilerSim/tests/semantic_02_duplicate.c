// EXPECT: semantic_error
// PURPOSE: duplicate declaration in the same scope (but legal redeclaration in an inner block)
int count = 0;
float count = 1.5;
{
    int count = 9;
}
