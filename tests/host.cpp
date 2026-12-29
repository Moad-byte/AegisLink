#include "../firmware/AegisLink/Protocol.h"
#include <iostream>
int main(){
  linkv2::Device device(std::string(64,'a'),std::string(32,'b'));
  std::string line;
  while(std::getline(std::cin,line)) std::cout<<device.receive(line)<<std::endl;
}
