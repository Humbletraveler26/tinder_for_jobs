"""
Simple inference script for fine-tuned Llama 3.2 3B model

Usage:
    python inference.py --model_path ./llama3_2_3b_finetuned --prompt "Your prompt here"
"""

import argparse
import torch
from unsloth import FastLanguageModel


def load_model(model_path, max_seq_length=2048, load_in_4bit=True):
    """Load fine-tuned model and tokenizer"""
    print(f"Loading model from {model_path}...")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_path,
        max_seq_length=max_seq_length,
        dtype=None,
        load_in_4bit=load_in_4bit,
    )

    # Enable inference mode for faster generation
    FastLanguageModel.for_inference(model)

    print("✓ Model loaded successfully")
    return model, tokenizer


def generate_response(
    model,
    tokenizer,
    prompt,
    max_new_tokens=256,
    temperature=0.7,
    top_p=0.9,
    top_k=50,
    repetition_penalty=1.1,
):
    """Generate response from the model"""

    # Tokenize input
    inputs = tokenizer([prompt], return_tensors="pt").to("cuda")

    # Generate
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            repetition_penalty=repetition_penalty,
            use_cache=True,
            do_sample=True if temperature > 0 else False,
        )

    # Decode
    response = tokenizer.batch_decode(outputs, skip_special_tokens=True)[0]
    return response


def format_prompt(instruction, input_text=""):
    """Format prompt in training format"""
    if input_text:
        return f"""### Instruction:
{instruction}

### Input:
{input_text}

### Response:
"""
    else:
        return f"""### Instruction:
{instruction}

### Response:
"""


def main():
    parser = argparse.ArgumentParser(description="Run inference with fine-tuned model")
    parser.add_argument(
        "--model_path",
        type=str,
        default="./llama3_2_3b_finetuned",
        help="Path to fine-tuned model",
    )
    parser.add_argument(
        "--prompt",
        type=str,
        help="Prompt for generation",
    )
    parser.add_argument(
        "--instruction",
        type=str,
        help="Instruction (alternative to prompt)",
    )
    parser.add_argument(
        "--input",
        type=str,
        default="",
        help="Input context (optional, used with instruction)",
    )
    parser.add_argument(
        "--max_tokens",
        type=int,
        default=256,
        help="Maximum tokens to generate",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Sampling temperature (0.0 = greedy)",
    )
    parser.add_argument(
        "--top_p",
        type=float,
        default=0.9,
        help="Nucleus sampling threshold",
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode",
    )

    args = parser.parse_args()

    # Load model
    model, tokenizer = load_model(args.model_path)

    if args.interactive:
        print("\n" + "="*50)
        print("Interactive Mode - Type 'quit' to exit")
        print("="*50 + "\n")

        while True:
            instruction = input("\nInstruction: ").strip()
            if instruction.lower() in ['quit', 'exit', 'q']:
                break

            input_text = input("Input (optional, press Enter to skip): ").strip()

            prompt = format_prompt(instruction, input_text)
            print("\n" + "-"*50)
            response = generate_response(
                model,
                tokenizer,
                prompt,
                max_new_tokens=args.max_tokens,
                temperature=args.temperature,
                top_p=args.top_p,
            )

            # Extract only the response part
            if "### Response:" in response:
                response = response.split("### Response:")[-1].strip()

            print(response)
            print("-"*50)

    else:
        # Single inference
        if args.instruction:
            prompt = format_prompt(args.instruction, args.input)
        elif args.prompt:
            prompt = args.prompt
        else:
            print("Error: Provide either --prompt or --instruction")
            return

        print("\nPrompt:")
        print(prompt)
        print("\n" + "="*50)
        print("Response:")
        print("="*50)

        response = generate_response(
            model,
            tokenizer,
            prompt,
            max_new_tokens=args.max_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
        )

        # Extract only the response part if formatted
        if "### Response:" in response:
            response = response.split("### Response:")[-1].strip()

        print(response)


if __name__ == "__main__":
    main()
