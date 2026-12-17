// EXPECT: ok
// PURPOSE: block scopes - the same name may be redeclared in an inner block (shadowing)
int x = 1;
{
    int x = 5;
    x = x + 1;
}
x = x + 10;
