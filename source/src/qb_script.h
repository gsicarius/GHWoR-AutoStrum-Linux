// WoR's QB scripts, their bytecode and our readable form of it (local_docs/88): a compiler in both directions, the
// game's own forms. Names are written #XXXXXXXX (the game has no table of them); a name written as a word becomes its
// key. Every script of the game's qb.pab comes back byte for byte through Source and Compile
// (local_docs/evidence/88_qb_compiler/qb_script_test.cpp, run on the game's own scripts).
#pragma once

#include <cstdint>
#include <span>
#include <string>
#include <string_view>
#include <vector>

namespace qb {

// A name's key: lower case, '/' as '\', CRC-32 without the final inversion.
uint32_t Key(std::string_view name);
// A localized string's key: the same CRC of "\L" and the text in UTF-16LE (the text given in UTF-8).
uint32_t QsKey(std::string_view utf8_text);
// The CRC the keys use, over bytes as they are (the contents checksum of our scripts).
uint32_t Crc(std::span<const uint8_t> bytes, uint32_t crc = 0xFFFFFFFF);

// A script's body stored compressed (Okumura LZSS, 4096-byte window, a flag bit 1 for a literal).
std::vector<uint8_t> Lzss(std::span<const uint8_t> src, size_t size);

// The readable form of a body (if / elseif / else / endif, switch / case, random @w ... endrandom, <x>, $x, ...).
// False with `error` set when the bytecode does not follow the forms (none of the game's scripts).
bool Source(std::span<const uint8_t> body, std::string& text, std::string* error = nullptr);
// A body from the readable form.
bool Compile(std::string_view text, std::vector<uint8_t>& body, std::string* error = nullptr);

// A line in the form Source writes it (names #XXXXXXXX, struct literals written again), to find a line of Source's
// text from one written with names.
std::string CanonicalLine(std::string_view line);

// A file of "script name ... endscript" blocks, "//" comments anywhere (text after the name on its line starts the
// body without a newline, as the game's scripts with their parameters' defaults do).
struct Script {
  std::string name;
  uint32_t key = 0;
  uint32_t checksum = 0;
  std::vector<uint8_t> body;
};
bool CompileFile(std::string_view text, std::vector<Script>& scripts, std::string* error = nullptr);

}  // namespace qb
