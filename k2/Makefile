TASS ?= 64tass
BUILD_DIR ?= build

UPLOADER_SOURCE := k2uploader.asm
UPLOADER_KUP_APP := $(BUILD_DIR)/k2uploader.bin
UPLOADER_PGZ_APP := $(BUILD_DIR)/k2uploader.pgz
UPLOADER_KUP_LISTING := $(BUILD_DIR)/k2uploader-kup.lst
UPLOADER_PGZ_LISTING := $(BUILD_DIR)/k2uploader-pgz.lst

COREMGR_SOURCE := k2coremgr.asm
COREMGR_PGZ_APP := $(BUILD_DIR)/k2coremgr.pgz
COREMGR_KUP_APP := $(BUILD_DIR)/coremgr.kup
COREMGR_PGZ_LISTING := $(BUILD_DIR)/k2coremgr-pgz.lst
COREMGR_KUP_LISTING := $(BUILD_DIR)/k2coremgr-kup.lst

.PHONY: all uploader uploader-kup uploader-pgz \
	coremgr coremgr-kup coremgr-pgz clean

all: uploader coremgr

uploader: uploader-kup uploader-pgz
uploader-kup: $(UPLOADER_KUP_APP)
uploader-pgz: $(UPLOADER_PGZ_APP)

coremgr: coremgr-kup coremgr-pgz
coremgr-kup: $(COREMGR_KUP_APP)
coremgr-pgz: $(COREMGR_PGZ_APP)

$(BUILD_DIR):
	mkdir -p $@

$(UPLOADER_KUP_APP): $(UPLOADER_SOURCE) | $(BUILD_DIR)
	$(TASS) --quiet -b -L $(UPLOADER_KUP_LISTING) -o $@ $<
	@test "$$(wc -c < $@)" -eq 8192 || \
		(echo "$(UPLOADER_KUP_APP) must be exactly one 8 KiB KUP block"; exit 1)

$(UPLOADER_PGZ_APP): $(UPLOADER_SOURCE) | $(BUILD_DIR)
	$(TASS) --quiet --c256-pgz --output-exec=RUN -D PGZ_BUILD=1 \
		-L $(UPLOADER_PGZ_LISTING) -o $@ $<

$(COREMGR_PGZ_APP): $(COREMGR_SOURCE) | $(BUILD_DIR)
	$(TASS) --quiet --long-branch --c256-pgz --output-exec=RUN \
		-L $(COREMGR_PGZ_LISTING) -o $@ $<

$(COREMGR_KUP_APP): $(COREMGR_SOURCE) | $(BUILD_DIR)
	$(TASS) --quiet --long-branch -b -D COREMGR_KUP=1 \
		-L $(COREMGR_KUP_LISTING) -o $@ $<
	@test "$$(wc -c < $@)" -eq 16384 || \
		(echo "$(COREMGR_KUP_APP) must be exactly two 8 KiB KUP blocks"; exit 1)

clean:
	$(RM) -fr $(BUILD_DIR)
