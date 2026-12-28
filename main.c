/* STM32F407 : USART2, protocole texte. ADC simulé (Renode). */
#include <stdint.h>
#include <string.h>
#define REG(a) (*(volatile uint32_t *)(a))
#define RCC_AHB1ENR REG(0x40023830U)
#define RCC_APB1ENR REG(0x40023840U)
#define GPIOA_MODER REG(0x40020000U)
#define GPIOA_AFRL  REG(0x40020020U)
#define USART2_SR   REG(0x40004400U)
#define USART2_DR   REG(0x40004404U)
#define USART2_BRR  REG(0x40004408U)
#define USART2_CR1  REG(0x4000440CU)

static void uart_init(void)
{
    RCC_AHB1ENR |= 1U;
    RCC_APB1ENR |= 1U << 17;
    GPIOA_MODER |= (2U << 4) | (2U << 6);
    GPIOA_AFRL  |= (7U << 8) | (7U << 12);
    USART2_BRR = 0x8BU;                       /* 115200 bauds à 16 MHz */
    USART2_CR1 = (1U << 13) | (1U << 3) | (1U << 2);
}

static void envoyer(const char *s)
{
    while (*s != '\0') {
        while ((USART2_SR & (1U << 7)) == 0U) { }
        USART2_DR = (uint32_t)*s++;
    }
}

static uint16_t lire_adc(void)
{
    static const uint16_t valeurs[] = {2040U, 2048U, 2055U, 2046U};
    static uint8_t i = 0U;
    i = (uint8_t)((i + 1U) % 4U);
    return valeurs[i];
}

static void envoyer_nombre(uint16_t v)
{
    char t[8];
    uint8_t p = 6U;
    t[6] = '\n';
    t[7] = '\0';
    do { t[--p] = (char)('0' + (v % 10U)); v /= 10U; } while (v != 0U);
    envoyer(&t[p]);
}

static void traiter(const char *cmd)
{
    if (strcmp(cmd, "VERSION?") == 0)   { envoyer("V1.0\n"); }
    else if (strcmp(cmd, "ADC?") == 0)  { envoyer_nombre(lire_adc()); }
    else                                { envoyer("ERR:CMD\n"); }
}

int main(void)
{
    char ligne[32];
    uint8_t n = 0U, trop_long = 0U;
    uart_init();
    for (;;) {
        if ((USART2_SR & (1U << 5)) == 0U) { continue; }
        char c = (char)USART2_DR;
        if (c == '\n') {
            ligne[n] = '\0';
            if (trop_long != 0U) { envoyer("ERR:LONG\n"); }
            else                 { traiter(ligne); }
            n = 0U; trop_long = 0U;
        } else if (c != '\r') {
            if (n < (sizeof(ligne) - 1U)) { ligne[n++] = c; }
            else { trop_long = 1U; }
        }
    }
}
