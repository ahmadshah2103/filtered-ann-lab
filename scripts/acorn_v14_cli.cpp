// Minimal ACORN CLI for the v14 filtered-ANN head-to-head.
// build:  acorn_v14_cli build <vectors.f32> <n> <dim> <index_path> <M> <gamma> <M_beta>
// serve:  acorn_v14_cli serve <index_path> <n> <dim>
//         stdin lines: SEARCH <k> <ef>
//         then dim float32 query bytes, then n uint8 mask bytes
//         stdout: one JSON hits object per SEARCH

#include <faiss/IndexACORN.h>
#include <faiss/index_io.h>

#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

static std::vector<float> read_f32(const std::string& path, size_t expect) {
    std::ifstream in(path, std::ios::binary);
    if (!in) {
        throw std::runtime_error("cannot open " + path);
    }
    std::vector<float> data(expect);
    in.read(reinterpret_cast<char*>(data.data()), static_cast<std::streamsize>(expect * sizeof(float)));
    if (static_cast<size_t>(in.gcount()) != expect * sizeof(float)) {
        throw std::runtime_error("truncated float file " + path);
    }
    return data;
}

static void write_hits(const std::vector<faiss::idx_t>& labels, const std::vector<float>& dists, int k) {
    std::cout << "{\"ids\":[";
    for (int i = 0; i < k; ++i) {
        if (i) {
            std::cout << ",";
        }
        std::cout << static_cast<long long>(labels[static_cast<size_t>(i)]);
    }
    std::cout << "],\"dists\":[";
    for (int i = 0; i < k; ++i) {
        if (i) {
            std::cout << ",";
        }
        std::cout << dists[static_cast<size_t>(i)];
    }
    std::cout << "]}" << std::endl;
}

int main(int argc, char** argv) {
    try {
        if (argc < 2) {
            std::fprintf(stderr, "usage: %s build|serve ...\n", argv[0]);
            return 2;
        }
        std::string cmd = argv[1];
        if (cmd == "build") {
            if (argc != 9) {
                std::fprintf(stderr, "build args: vectors n dim index M gamma M_beta\n");
                return 2;
            }
            std::string vec_path = argv[2];
            int n = std::atoi(argv[3]);
            int dim = std::atoi(argv[4]);
            std::string index_path = argv[5];
            int M = std::atoi(argv[6]);
            int gamma = std::atoi(argv[7]);
            int M_beta = std::atoi(argv[8]);
            auto xb = read_f32(vec_path, static_cast<size_t>(n) * static_cast<size_t>(dim));
            std::vector<int> metadata(static_cast<size_t>(n), 0);
            faiss::IndexACORNFlat index(dim, M, gamma, metadata, M_beta);
            index.acorn.efConstruction = 128;
            index.add(n, xb.data());
            faiss::write_index(&index, index_path.c_str());
            return 0;
        }
        if (cmd == "serve") {
            if (argc != 5) {
                std::fprintf(stderr, "serve args: index n dim\n");
                return 2;
            }
            std::string index_path = argv[2];
            int n = std::atoi(argv[3]);
            int dim = std::atoi(argv[4]);
            faiss::Index* raw = faiss::read_index(index_path.c_str());
            auto* index = dynamic_cast<faiss::IndexACORNFlat*>(raw);
            if (!index) {
                std::fprintf(stderr, "index is not IndexACORNFlat\n");
                delete raw;
                return 1;
            }
            std::cout << "READY" << std::endl;
            std::string line;
            std::vector<float> xq(static_cast<size_t>(dim));
            std::vector<char> mask(static_cast<size_t>(n));
            while (std::getline(std::cin, line)) {
                if (line == "QUIT") {
                    break;
                }
                int k = 10;
                int ef = 64;
                if (std::sscanf(line.c_str(), "SEARCH %d %d", &k, &ef) != 2) {
                    std::fprintf(stderr, "bad command %s\n", line.c_str());
                    delete raw;
                    return 1;
                }
                std::cin.read(reinterpret_cast<char*>(xq.data()), static_cast<std::streamsize>(dim * sizeof(float)));
                std::cin.read(mask.data(), n);
                index->acorn.efSearch = ef;
                std::vector<faiss::idx_t> labels(static_cast<size_t>(k), -1);
                std::vector<float> dists(static_cast<size_t>(k), 0.0f);
                index->search(1, xq.data(), k, dists.data(), labels.data(), mask.data());
                write_hits(labels, dists, k);
            }
            delete raw;
            return 0;
        }
        std::fprintf(stderr, "unknown command %s\n", cmd.c_str());
        return 2;
    } catch (const std::exception& ex) {
        std::fprintf(stderr, "acorn_v14_cli error: %s\n", ex.what());
        return 1;
    }
}
