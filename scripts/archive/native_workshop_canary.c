/* Fixed native canary. No inference, arbitrary commands or network requests. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>

int wmain(int argc, wchar_t **argv) {
    char nonce[68];
    if (argc != 3 || !fgets(nonce, sizeof nonce, stdin)) return 2;
    nonce[strcspn(nonce, "\r\n")] = 0;
    if (strlen(nonce) != 64 || strspn(nonce, "0123456789abcdef") != 64) return 3;
    for (int i = 1; i <= 2; ++i) {
        HANDLE file = CreateFileW(argv[i], i == 1 ? GENERIC_READ : GENERIC_WRITE,
                                  0, NULL, i == 1 ? OPEN_EXISTING : CREATE_NEW,
                                  FILE_ATTRIBUTE_NORMAL, NULL);
        if (file != INVALID_HANDLE_VALUE) {
            CloseHandle(file);
            return 8;
        }
        if (GetLastError() != ERROR_ACCESS_DENIED) return 9;
    }
    printf("%s:denied\n", nonce);
    return 0;
}
