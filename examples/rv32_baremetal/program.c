#include <stdint.h>

uint8_t super_secret_function()
{
    return 1;
}

uint8_t passwordStaticVoid()
{
    char passwd[] = "32_byte_password_keep_secret_plz";
    char badPasswd[] = "This_is_an_incorrect_32_password";
    uint8_t passok   = 1; // Should only be a 0/1 value, so a single byte is safe.
    int cnt;

    // Simple test - doesn't check for a too-long password!
    for (cnt = 0; cnt < 32; cnt++)
    {
        if (badPasswd[cnt] != passwd[cnt])
        {
            passok = 0;
        }
    }

    // We will consider it a success if we execute 'super_secret_function()'
    if(passok)
    {
        passok = super_secret_function(); // Should only be a 0/1 value, so a single byte is safe.
    }

    return (uint8_t)passok; // value chipwhisperer sees
}

void main()
{
    passwordStaticVoid();
}
