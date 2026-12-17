// EXPECT: lexical_error
// PURPOSE: comment that is never closed
int a = 1;
/* this comment never ends
a = a + 1;
