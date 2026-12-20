// Pico SDK board definition for the Wildbits K2's RP2040
//
// -----------------------------------------------------
// NOTE: THIS HEADER IS ALSO INCLUDED BY ASSEMBLER SO
//       SHOULD ONLY CONSIST OF PREPROCESSOR DIRECTIVES
// -----------------------------------------------------

#ifndef _BOARDS_WILDBITS_K2_H
#define _BOARDS_WILDBITS_K2_H

pico_board_cmake_set(PICO_PLATFORM, rp2040)

// For board detection
#define WILDBITS_K2

// UART, LED, I2C and SPI defaults are deliberately undefined as they are wired
// differently on the K2. Leaving them undefined makes SDK helpers that rely on
// them fail to build instead of silently doing the wrong thing.

// // --- UART ---
// #ifndef PICO_DEFAULT_UART
// #define PICO_DEFAULT_UART 0
// #endif
// #ifndef PICO_DEFAULT_UART_TX_PIN
// #define PICO_DEFAULT_UART_TX_PIN 0
// #endif
// #ifndef PICO_DEFAULT_UART_RX_PIN
// #define PICO_DEFAULT_UART_RX_PIN 1
// #endif
//
// // --- LED ---
// #ifndef PICO_DEFAULT_LED_PIN
// #define PICO_DEFAULT_LED_PIN 25
// #endif
// // no PICO_DEFAULT_WS2812_PIN
//
// // --- I2C ---
// #ifndef PICO_DEFAULT_I2C
// #define PICO_DEFAULT_I2C 0
// #endif
// #ifndef PICO_DEFAULT_I2C_SDA_PIN
// #define PICO_DEFAULT_I2C_SDA_PIN 4
// #endif
// #ifndef PICO_DEFAULT_I2C_SCL_PIN
// #define PICO_DEFAULT_I2C_SCL_PIN 5
// #endif
//
// // --- SPI ---
// #ifndef PICO_DEFAULT_SPI
// #define PICO_DEFAULT_SPI 0
// #endif
// #ifndef PICO_DEFAULT_SPI_SCK_PIN
// #define PICO_DEFAULT_SPI_SCK_PIN 18
// #endif
// #ifndef PICO_DEFAULT_SPI_TX_PIN
// #define PICO_DEFAULT_SPI_TX_PIN 19
// #endif
// #ifndef PICO_DEFAULT_SPI_RX_PIN
// #define PICO_DEFAULT_SPI_RX_PIN 16
// #endif
// #ifndef PICO_DEFAULT_SPI_CSN_PIN
// #define PICO_DEFAULT_SPI_CSN_PIN 17
// #endif

// --- FLASH ---

#define PICO_BOOT_STAGE2_CHOOSE_W25Q080 1

#ifndef PICO_FLASH_SPI_CLKDIV
#define PICO_FLASH_SPI_CLKDIV 2
#endif

// K2 comes with a 16 MiB flash
pico_board_cmake_set_default(PICO_FLASH_SIZE_BYTES, (16 * 1024 * 1024))
#ifndef PICO_FLASH_SIZE_BYTES
#define PICO_FLASH_SIZE_BYTES (16 * 1024 * 1024)
#endif

#ifndef PICO_RP2040_B0_SUPPORTED
#define PICO_RP2040_B0_SUPPORTED 1
#endif

// No PICO_SMPS_MODE_PIN, PICO_VBUS_PIN or PICO_VSYS_PIN, as K2 has no Pico
// power-supply circuitry

// Occasionally the external crystal oscillator takes longer to stabilize than
// the default 6ms startup delay, which hangs the boot; bump up the delay to
// 64ms to give it more time. Adafruit is using 64 for all of their boards:
// https://github.com/raspberrypi/pico-sdk/issues/2234#issuecomment-2634677973
#ifndef PICO_XOSC_STARTUP_DELAY_MULTIPLIER
#define PICO_XOSC_STARTUP_DELAY_MULTIPLIER 64
#endif

#endif
