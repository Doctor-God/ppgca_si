from src.ppgca_si.parse import InstanceParser
import argparse


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename", type=str, help="File containing the instance input")

    args = parser.parse_args()
    filename = 'eil51_n500_uncorr-similar-weights_01.ttp'

    instance = InstanceParser(args.filename).parse()

    print(instance)


if __name__ == "__main__":
    main()