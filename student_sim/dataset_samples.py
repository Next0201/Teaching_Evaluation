samples = [
    {
        "problem_id": "custom_second_largest",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads n integers and prints the second largest distinct number.

Input:
The first line contains an integer n.
The second line contains n integers separated by spaces.

Output:
Print the second largest distinct number.

You may assume there are at least two distinct numbers.

Example:
Input:
5
1 3 4 4 2

Output:
3
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "5\n1 3 4 4 2\n", "output": "3"},
                {"input": "4\n10 9 8 7\n", "output": "9"},
                {"input": "6\n5 5 1 2 2 4\n", "output": "4"}
            ]
        }
    },
    {
        "problem_id": "custom_palindrome_check",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a string and checks whether it is a palindrome.

Input:
A single line containing a string.

Output:
Print "yes" if the string is a palindrome, otherwise print "no".

Example:
Input:
level

Output:
yes
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "level\n", "output": "yes"},
                {"input": "hello\n", "output": "no"},
                {"input": "a\n", "output": "yes"}
            ]
        }
    },
    {
        "problem_id": "custom_count_positive_negative_zero",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads n integers and counts how many are positive, negative, and zero.

Input:
The first line contains an integer n.
The second line contains n integers separated by spaces.

Output:
Print three integers separated by spaces:
the number of positive numbers, negative numbers, and zeros.

Example:
Input:
5
-1 0 3 2 0

Output:
2 1 2
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "5\n-1 0 3 2 0\n", "output": "2 1 2"},
                {"input": "4\n1 2 3 4\n", "output": "4 0 0"},
                {"input": "3\n-1 -2 0\n", "output": "0 2 1"}
            ]
        }
    },
    {
        "problem_id": "custom_first_non_repeating_char",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a string and prints the first non-repeating character.

Input:
A single line containing a string.

Output:
Print the first character that appears exactly once.
If there is no such character, print -1.

Example:
Input:
swiss

Output:
w
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "swiss\n", "output": "w"},
                {"input": "aabbcc\n", "output": "-1"},
                {"input": "leetcode\n", "output": "l"}
            ]
        }
    },
    {
        "problem_id": "custom_rotate_string_left",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a string and an integer k, then rotates the string to the left by k positions.

Input:
The first line contains a string s.
The second line contains an integer k.

Output:
Print the rotated string.

Note:
If k is greater than the length of the string, rotate by k modulo the string length.

Example:
Input:
abcdef
2

Output:
cdefab
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "abcdef\n2\n", "output": "cdefab"},
                {"input": "hello\n7\n", "output": "llohe"},
                {"input": "a\n10\n", "output": "a"}
            ]
        }
    },
    {
        "problem_id": "custom_merge_sorted_lists",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads two sorted integer lists and prints the merged sorted list.

Input:
The first line contains an integer n.
The second line contains n sorted integers.
The third line contains an integer m.
The fourth line contains m sorted integers.

Output:
Print the merged sorted list as space-separated integers.

Example:
Input:
3
1 3 5
4
2 4 6 8

Output:
1 2 3 4 5 6 8
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "3\n1 3 5\n4\n2 4 6 8\n", "output": "1 2 3 4 5 6 8"},
                {"input": "2\n1 2\n2\n3 4\n", "output": "1 2 3 4"},
                {"input": "3\n1 2 2\n3\n2 3 5\n", "output": "1 2 2 2 3 5"}
            ]
        }
    },
    {
        "problem_id": "custom_longest_word",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a sentence and prints the longest word.

Input:
A single line containing a sentence with words separated by spaces.

Output:
Print the longest word.
If there are multiple longest words, print the first one.

Example:
Input:
I love programming very much

Output:
programming
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "I love programming very much\n", "output": "programming"},
                {"input": "cat dog elephant ant\n", "output": "elephant"},
                {"input": "one two six\n", "output": "one"}
            ]
        }
    },
    {
        "problem_id": "custom_remove_duplicates_keep_order",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a list of integers and removes duplicate values while keeping the first occurrence order.

Input:
The first line contains an integer n.
The second line contains n integers separated by spaces.

Output:
Print the resulting list as space-separated integers.

Example:
Input:
7
1 2 2 3 1 4 3

Output:
1 2 3 4
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {"input": "7\n1 2 2 3 1 4 3\n", "output": "1 2 3 4"},
                {"input": "5\n5 5 5 5 5\n", "output": "5"},
                {"input": "6\n3 1 3 2 1 4\n", "output": "3 1 2 4"}
            ]
        }
    },
    {
        "problem_id": "custom_frequency_of_words",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a sentence and prints the frequency of each word in order of first appearance.

Input:
A single line containing words separated by spaces.

Output:
For each distinct word, print one line in the format:
word count

Example:
Input:
apple banana apple orange banana apple

Output:
apple 3
banana 2
orange 1
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {
                    "input": "apple banana apple orange banana apple\n",
                    "output": "apple 3\nbanana 2\norange 1"
                },
                {
                    "input": "one two two three three three\n",
                    "output": "one 1\ntwo 2\nthree 3"
                },
                {
                    "input": "hi\n",
                    "output": "hi 1"
                }
            ]
        }
    },
    {
        "problem_id": "custom_matrix_row_sums",
        "task_type": "stdin_stdout",
        "prompt": """Write a program that reads a matrix and prints the sum of each row.

Input:
The first line contains two integers r and c, the number of rows and columns.
The next r lines each contain c integers.

Output:
Print r lines, where each line contains the sum of one row.

Example:
Input:
3 3
1 2 3
4 5 6
7 8 9

Output:
6
15
24
""",
        "verification_info": {
            "language": "python",
            "test_cases": [
                {
                    "input": "3 3\n1 2 3\n4 5 6\n7 8 9\n",
                    "output": "6\n15\n24"
                },
                {
                    "input": "2 2\n1 1\n2 2\n",
                    "output": "2\n4"
                },
                {
                    "input": "1 4\n5 6 7 8\n",
                    "output": "26"
                }
            ]
        }
    }
]