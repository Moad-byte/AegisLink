#pragma once
#include <string>
#include <cstdint>
#include <cstdlib>
#ifdef ARDUINO
#include <Crypto.h>
#include <SHA256.h>
#else
#include <openssl/hmac.h>
#endif

namespace linkv2 {
using std::string;
inline string tag(const string& key, const string& body) {
  uint8_t out[32];
#ifdef ARDUINO
  SHA256 hash;
  hash.resetHMAC(key.data(), key.size());
  hash.update(body.data(), body.size());
  hash.finalizeHMAC(key.data(), key.size(), out, sizeof out);
#else
  HMAC(EVP_sha256(), key.data(), int(key.size()),
       (const unsigned char*)body.data(), body.size(), out, nullptr);
#endif
  const char* digits="0123456789abcdef";
  string hex;
  for(auto b:out) {hex+=digits[b>>4]; hex+=digits[b&15];}
  return hex;
}
struct Device {
  string key, boot, previous, cached;
  uint32_t last=0;
  bool led=false;
  Device(string k,string b):key(k),boot(b){}
  string sign(const string& s) {return s+"|"+tag(key,s);}
  string receive(const string& s) {
    if(s.size()<67 || s.size()>200 || s[s.size()-65]!='|') return "";
    string body=s.substr(0,s.size()-65), mac=tag(key,body);
    volatile unsigned diff=0;
    for(size_t i=0;i<64;i++) diff=diff | (mac[i]^s[body.size()+1+i]);
    if(diff) return "";
    if(body.size()==34 && body.substr(0,2)=="H|")
      return sign("S|"+body.substr(2)+"|"+boot+"|"+std::to_string(last));
    string prefix="C|"+boot+"|";
    if(body.compare(0,prefix.size(),prefix)!=0) return "";
    size_t end=body.find('|',prefix.size());
    if(end==string::npos) return "";
    string number=body.substr(prefix.size(),end-prefix.size()), cmd=body.substr(end+1);
    if(number.empty() || number.size()>9 || number[0]=='0' ||
       number.find_first_not_of("0123456789")!=string::npos) return "";
    uint32_t n=strtoul(number.c_str(),nullptr,10);
    if(n==last && body==previous) return cached; // retry after lost ACK
    if(n<=last || (cmd!="ON" && cmd!="OFF" && cmd!="PING")) return "";
    if(cmd!="PING") led=(cmd=="ON");
    previous=body;
    last=n;
    cached=sign("A|"+boot+"|"+number+"|"+cmd+"|"+(led?"1":"0"));
    return cached;
  }
};
}
