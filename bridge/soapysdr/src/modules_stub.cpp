// SDRME_SDR: replaces SoapySDR's lib/Modules.in.cpp in the bundled SoapyRemote client library (GPL-3.0-or-later).
// The remote client is linked into the library itself, so no plugin is ever searched for or loaded from disk. That
// keeps the library to one file and stops it picking up radio plugins from another SoapySDR on the PC.
#include <SoapySDR/Modules.hpp>
#include <map>
#include <string>
#include <vector>

std::string getEnvImpl(const char *) { return ""; }

std::string &getModuleLoading(void)
{
    static std::string moduleLoading;
    return moduleLoading;
}

std::map<std::string, SoapySDR::Kwargs> &getLoaderResults(void)
{
    static std::map<std::string, SoapySDR::Kwargs> results;
    return results;
}

void automaticLoadModules(void) {}

namespace SoapySDR
{
std::string getRootPath(void) { return ""; }
std::vector<std::string> listSearchPaths(void) { return {}; }
std::vector<std::string> listModules(void) { return {}; }
std::vector<std::string> listModules(const std::string &) { return {}; }
std::string loadModule(const std::string &) { return "plugins are not supported in this build"; }
Kwargs getLoaderResult(const std::string &) { return Kwargs(); }
std::string getModuleVersion(const std::string &) { return ""; }
std::string unloadModule(const std::string &) { return "plugins are not supported in this build"; }
void loadModules(void) {}
void unloadModules(void) {}
ModuleManager::ModuleManager(const bool) {}
ModuleManager::~ModuleManager(void) {}
ModuleVersion::ModuleVersion(const std::string &) {}
}
