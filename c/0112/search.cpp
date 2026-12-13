// Search puncture sets up to affine basis permutations for a bad 5-space.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint64_t;

struct Hyperplane {
    Mask support;
    std::array<Mask, 31> halves;
};

std::vector<Hyperplane> hyperplanes() {
    std::array<Mask, 64> planes{};
    for (int normal = 1; normal < 64; ++normal) {
        for (int point = 0; point < 64; ++point) {
            if (std::popcount(static_cast<unsigned>(normal & point)) % 2 == 0)
                planes[normal] |= Mask{1} << point;
        }
    }
    std::vector<Hyperplane> result;
    for (int normal = 1; normal < 64; ++normal) for (int side : {0, 1}) {
        Hyperplane plane{side == 0 ? planes[normal] : ~planes[normal], {}};
        int i = 0;
        for (int split = 1; split < 64; ++split) {
            if (split < (split ^ normal)) plane.halves.at(i++) = plane.support & planes[split];
        }
        if (i != 31) throw std::runtime_error("wrong number of hyperplane partitions");
        result.push_back(plane);
    }
    return result;
}

bool witness(Mask punctures, const std::vector<Hyperplane>& planes) {
    for (const auto& plane : planes) {
        const Mask inside = punctures & plane.support;
        const int size = std::popcount(inside);
        if (size < 3) continue;
        Mask centers = plane.support;
        for (const Mask half : plane.halves) {
            const int first = std::popcount(inside & half);
            if (first < 3) centers &= half;
            if (size - first < 3) centers &= plane.support ^ half;
            if (!centers) break;
        }
        if (centers) return true;
        if (size >= 12) throw std::runtime_error("counterexample to hyperplane witness lemma");
    }
    return false;
}

class BasisOrbits {
public:
    explicit BasisOrbits(int target): target_(target), planes_(hyperplanes()) {
        // Points are the sums of odd subsets of the seven basis vertices.
        for (int point = 0; point < 64; ++point) {
            const unsigned odd = (point << 1) | (1 ^ (std::popcount(static_cast<unsigned>(point)) % 2));
            if (std::popcount(odd) == 1) basis_ |= Mask{1} << point;
            else extra_.push_back(odd);
        }
        std::array<int, 7> permutation{0, 1, 2, 3, 4, 5, 6};
        do {
            std::array<Mask, 57> mapped{};
            for (int i = 0; i < 57; ++i) {
                unsigned image = 0;
                for (int j = 0; j < 7; ++j) if (extra_[i] & (1 << j)) image |= 1 << permutation[j];
                const int index = std::lower_bound(extra_.begin(), extra_.end(), image) - extra_.begin();
                mapped[i] = Mask{1} << (56 - index);
            }
            permutations_.push_back(mapped);
        } while (std::next_permutation(permutation.begin(), permutation.end()));
    }

    void run() {
        visit(0, 0, 0, basis_);
        for (int i = 0; i < target_; ++i) std::cout << i << " extra points: " << counts_[i] << " canonical prefixes\n";
        std::cout << counts_[target_] << " orbits on " << target_ << " extra points\n";
        std::cout << counts_[target_] - missed_.size() << " orbits have a bad 5-space from a hyperplane. "
                  << missed_.size() << " pass this test.\n";
        for (Mask punctures : missed_) {
            std::cout << "Passing set:";
            for (int point = 0; point < 64; ++point) if (punctures & (Mask{1} << point)) std::cout << ' ' << point;
            std::cout << '\n';
        }
    }

private:
    bool canonical(Mask mask, int filled) const {
        for (const auto& mapped : permutations_) {
            Mask image = 0;
            for (int i = 0; i < filled; ++i) image |= mapped[selected_[i]];
            if (image > mask) return false;
        }
        return true;
    }

    void visit(int start, int filled, Mask mask, Mask punctures) {
        ++counts_[filled];
        if (filled == target_) {
            if (!witness(punctures, planes_)) missed_.push_back(punctures);
            return;
        }
        for (int index = start; index <= 57 - (target_ - filled); ++index) {
            const Mask next = mask | (Mask{1} << (56 - index));
            selected_[filled] = index;
            if (canonical(next, filled+1)) visit(index+1, filled+1, next, punctures | (Mask{1} << (extra_[index] >> 1)));
        }
    }

    int target_;
    std::vector<Hyperplane> planes_;
    std::vector<unsigned> extra_;
    std::vector<std::array<Mask, 57>> permutations_;
    std::array<int, 7> selected_{};
    std::array<int, 8> counts_{};
    Mask basis_ = 0;
    std::vector<Mask> missed_;
};

int main(int argc, char** argv) {
    const int count = argc == 2 ? std::stoi(argv[1]) : 7;
    if (argc > 2 || count < 0 || count > 7) return 1;
    BasisOrbits(count).run();
}
